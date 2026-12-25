// =========================================================
// 소스명   : 060.store.js
// 레이어   : Layer 2 (서비스) — Layer 0~1 참조
// 모듈명   : SNW.Store · SNW.StoreBridge
// ---------------------------------------------------------
// 기능 요약:
//  - Store: 경량 Observable(get·set·subscribe·watch)
//  - StoreBridge: /ws/state → Store 자동 반영, normalizeSession()으로 세션 객체 정규화
//  - refreshNow(): GET /state 반영, WS 수신이 더 새로우면 응답 폐기·진행 중 재요청은 끝난 뒤 1회 더 조회
//  - start() / stop(): 브리지 구독 시작·해제
// 관련 문서:
//  - STATE §6.4.4 · API §4.1 · API §4.2
// =========================================================
window.SNW = window.SNW || {};
(function (SNW) {
	'use strict';

	// =====================================================
	// Store (Observable)
	// =====================================================
	class Store {
		constructor(initial) {
			this._state = Object.assign({}, initial);
			this._subs = new Set();
		}

		get() { return this._state; }

		subscribe(fn) {
			this._subs.add(fn);
			return () => this._subs.delete(fn);
		}

		/** patch(얕은 병합) 후 구독자 알림 */
		set(patch) {
			const prev = this._state;
			this._state = Object.assign({}, prev, patch);
			this._subs.forEach(fn => {
				try { fn(this._state, prev); }
				catch (e) { SNW.LogUtil.error('[Store]', e); }
			});
		}

		/** 특정 키만 관찰 */
		watch(key, fn) {
			let last = this._state[key];
			return this.subscribe((s) => {
				if (s[key] !== last) {
					const prev = last;
					last = s[key];
					fn(s[key], prev);
				}
			});
		}
	}

	// =====================================================
	// 전역 싱글톤 Store
	// =====================================================
	SNW.Store = new Store({
		// 서버 상태
		control: null, // /state.control
		sim: null, // /state.sim
		time: null, // control.time
		system: null, // control.system (uptimeMs/epochNowMs)
		session: null, // [v0204 Stage 3] Session 스냅샷

		// [Stage 10 P0-4] Comfort 자동 모드
		autoComfortEnabled: false,
		autoComfortLastEvalMs: 0,

		// [Stage 10.1 Option A] 하드웨어 타이머 상태
		hardwareTimerActive: false,
		hardwareTimerRemainSec: 0,

		// 파생 상태
		lastUpdateMs: 0,
		connection: 'offline', // 'online' | 'offline' | 'polling'
		fsmState: 0,
		fsmReason: 0,

		// 사용자 컨텍스트
		level: (SNW.LevelUtil && SNW.LevelUtil.current) ? SNW.LevelUtil.current() : 'L1'
	});


	// =====================================================
	// 세션 정규화 헬퍼 (R-1 + Phase 2 AUTO 확장)
	// =====================================================
	const SESSION_TYPE_NAMES = ['NONE', 'PLAYLIST', 'PRESET', 'FIXED', 'AUTO_FULL', 'AUTO_SELECT'];
	const SESSION_TRIGGER_NAMES = ['NONE', 'MANUAL', 'SCHEDULE', 'AUTO_COMFORT', 'MANUAL_AUTO_FULL', 'MANUAL_AUTO_SELECT'];

	function normalizeSession(s) {
		if (!s || typeof s !== 'object') {
			return {
				type: 0,
				typeName: 'NONE',
				trigger: 0,
				triggerName: 'NONE',
				state: 'IDLE',
				active: false,
				name: '',
				presetCode: '',
				styleCode: '',
				elapsedSec: 0,
				remainSec: 0,
				totalSec: 0
			};
		}

		let typeNum = 0;
		let typeName = 'NONE';
		if (typeof s.type === 'number') {
			typeNum = s.type;
			typeName = SESSION_TYPE_NAMES[typeNum] || (s.typeName || 'NONE');
		} else if (typeof s.type === 'string') {
			typeName = s.type.toUpperCase();
			typeNum = SESSION_TYPE_NAMES.indexOf(typeName);
			if (typeNum < 0) typeNum = 0;
		} else if (s.typeName) {
			typeName = String(s.typeName).toUpperCase();
			typeNum = SESSION_TYPE_NAMES.indexOf(typeName);
			if (typeNum < 0) typeNum = 0;
		}

		let trigNum = 0;
		let trigName = 'NONE';
		if (typeof s.trigger === 'number') {
			trigNum = s.trigger;
			trigName = SESSION_TRIGGER_NAMES[trigNum] || 'NONE';
		} else if (typeof s.trigger === 'string') {
			trigName = s.trigger.toUpperCase();
			trigNum = SESSION_TRIGGER_NAMES.indexOf(trigName);
			if (trigNum < 0) trigNum = 0;
		}

		let stateStr = 'IDLE';
		if (typeof s.state === 'string') {
			stateStr = (s.state.toUpperCase() === 'RUNNING') ? 'ACTIVE' : s.state.toUpperCase();
		} else if (typeof s.state === 'number') {
			stateStr = (s.state === 1) ? 'PAUSED' : ((s.state === 2) ? 'COMPLETED' : 'ACTIVE');
		}

		const rawActive = (s.active !== undefined) ? Boolean(s.active) : true;
		const activeBool = Boolean(rawActive && typeName !== 'NONE' && stateStr !== 'COMPLETED');

		return Object.assign({}, s, {
			type: typeNum,
			typeName: typeName,
			trigger: trigNum,
			triggerName: trigName,
			state: stateStr,
			active: activeBool
		});
	}

	// =====================================================
	// StoreBridge (WS → Store)
	// =====================================================
	// [0204_017 P5] 단조 시계 (WS 수신 시각 vs REST 요청 시각 비교용)
	const _nowMono = () => ((typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now());

	SNW.StoreBridge = {
		_started: false,
		_unsubs: [],
		_lastWsMs: -1, // 마지막 /ws/state 메시지 수신 시각 (_nowMono 기준)
		_refreshing: null, // 진행 중인 refreshNow 루프 Promise
		_refreshAgain: false, // 진행 중 추가 요청 → 현재 조회 후 새로 1회 더 조회
		normalizeSession: normalizeSession,

		/**
		 * GET /api/v001/state → Store 반영.
		 * [0204_017 P5] 오래된 응답 덮어쓰기 방지 (STATE §6.4.4):
		 *  ① 요청 이후 /ws/state 를 수신했다면 그 GET 응답은 폐기 (WS 값이 더 새롭다)
		 *  ② 진행 중에 다시 호출되면 기존 요청에 합치지 않고, 끝난 뒤 새 GET 을 1회 더 보낸다.
		 *     (_fetch 의 GET dedupe 로 '조작 이전에 보낸 요청'을 재사용하면 요청 시각 판정이 틀어짐 — CI O-2 실측)
		 */
		refreshNow() {
			if (!SNW.Api || typeof SNW.Api.getState !== 'function') return Promise.resolve(null);
			if (this._refreshing) {
				this._refreshAgain = true;
				return this._refreshing;
			}
			this._refreshing = (async () => {
				let st = null;
				try {
					do {
						this._refreshAgain = false;
						const reqAt = _nowMono();
						try {
							st = await SNW.Api.getState();
						} catch {
							st = null;
							continue;
						}
						if (this._lastWsMs > reqAt) {
							SNW.LogUtil.debug('[StoreBridge] refreshNow 응답 폐기 (요청 후 WS 상태 수신)');
							continue;
						}
						this._applyState(st);
					} while (this._refreshAgain);
					return st;
				} finally {
					this._refreshing = null;
				}
			})();
			return this._refreshing;
		},

		_applyState(st) {
			if (!st || !st.control) return;
			SNW.Store.set({
				lastUpdateMs: Date.now(),
				connection: 'online',
				control: st.control,
				time: st.control.time || null,
				system: st.control.system || null,
				fsmState: (st.control.stateCode != null) ? st.control.stateCode : 0,
				fsmReason: (st.control.reasonCode != null) ? st.control.reasonCode : 0,
				session: normalizeSession(st.control.session),
				...(st.sim ? { sim: st.sim } : {})
			});
		},

		start() {
			if (this._started) return;
			this._started = true;

			const wsState = SNW.WsManager.get('state');
			if (!wsState) {
				SNW.LogUtil.warn('[StoreBridge] state 채널 없음');
				return;
			}

			const unsubMsg = wsState.onMessage((data) => {
				this._lastWsMs = _nowMono();
				const ctl = (data && data.control) || null;
				const sim = (data && data.sim) || null;

				const patch = {
					lastUpdateMs: Date.now(),
					connection: 'online'
				};

				if (ctl) {
					patch.control = ctl;
					patch.time = ctl.time || null;
					patch.system = ctl.system || null;
					patch.fsmState = (ctl.stateCode != null) ? ctl.stateCode : 0;
					patch.fsmReason = (ctl.reasonCode != null) ? ctl.reasonCode : 0;
					patch.session = normalizeSession(ctl.session); // [v0204 R-1] 정규화 적용
				}
				if (sim) {
					patch.sim = sim;
				}

				SNW.Store.set(patch);
			});

			wsState.onOpen(() => {
				SNW.Store.set({ connection: 'online' });
			});

			wsState.onClose(() => {
				SNW.Store.set({ connection: 'offline' });
			});

			this._unsubs.push(unsubMsg);
			this.refreshNow();
		},

		stop() {
			this._unsubs.forEach(fn => fn());
			this._unsubs = [];
			this._started = false;
		}
	};

})(window.SNW);
