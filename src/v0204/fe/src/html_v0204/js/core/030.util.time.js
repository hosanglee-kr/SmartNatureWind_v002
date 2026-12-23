// =========================================================
// 소스명   : 030.util.time.js
// 레이어   : Layer 1 (유틸) — SNW.C 참조
// 모듈명   : SNW.TimeUtil (시간 변환·표시)
// ---------------------------------------------------------
// 기능 요약:
//  - uptimeToDate(): uptimeMs 필드 → 절대 시각(control.system 기준, epochNowMs=0이면 null)
//  - secToMmss() / msToSecLabel() / epochToTimeStr() / clockStr(): 표시 형식 변환
//  - startClock() / stopClock(): 요소별 1초 시계 갱신
// 관련 문서:
//  - API §1.4.2 · API §1.4.5
// =========================================================
window.SNW = window.SNW || {};
(function(SNW) {
	'use strict';
	
	const _clockMap = new WeakMap();

	SNW.TimeUtil = {
		/**
		 * uptimeMs → 절대 시각 (Date)
		 * @param {number} fieldMs  uptimeMs 필드 값
		 * @param {object} system   { uptimeMs, epochNowMs } (control.system)
		 * @returns {Date|null}     epochNowMs=0이면 null
		 */
		uptimeToDate(fieldMs, system) {
			if (!system || !system.epochNowMs || system.epochNowMs === 0) return null;
			const serverBootMs = system.epochNowMs - system.uptimeMs;
			return new Date(serverBootMs + fieldMs);
		},
		
		/** durationSec → "mm:ss" */
		secToMmss(sec) {
			if (!Number.isFinite(sec) || sec < 0) return "00:00";
			const m = Math.floor(sec / 60);
			const s = Math.floor(sec % 60);
			return `${String(m).padStart(2,'0')}:${String(s).padStart(2,'0')}`;
		},
		
		/** durationMs → "N.N초" or "N.Ns" */
		msToSecLabel(ms) {
			const unit = (SNW.I18n ? SNW.I18n.t('unit.seconds') : '초');
			if (!Number.isFinite(ms) || ms < 0) return `0.0${unit}`;
			return (ms / 1000).toFixed(1) + unit;
		},
		
		/** epochms → "HH:MM:SS" */
		epochToTimeStr(epochMs) {
			if (!Number.isFinite(epochMs)) return "--:--:--";
			const d = new Date(epochMs);
			return `${String(d.getHours()).padStart(2,'0')}:` +
				`${String(d.getMinutes()).padStart(2,'0')}:` +
				`${String(d.getSeconds()).padStart(2,'0')}`;
		},
		
		/** control.time.{hour,min} → "HH:MM" or "--:--" */
		clockStr(hour, min) {
			if (hour < 0 || min < 0) return "--:--";
			return `${String(hour).padStart(2,'0')}:${String(min).padStart(2,'0')}`;
		},
		
		/** 1초 주기 시계 (WS 무관 UI 시계, 중복 방지) */
		startClock(el, getHmFn) {
			if (!el) return null;
			SNW.TimeUtil.stopClock(el);
			const tick = () => {
				const hm = getHmFn();
				el.textContent = SNW.TimeUtil.clockStr(hm.hour ?? -1, hm.min ?? -1);
			};
			tick();
			const id = setInterval(tick, 1000);
			_clockMap.set(el, id);
			return id;
		},

		/** 시계 인터벌 정리 */
		stopClock(el) {
			if (!el) return;
			const prev = _clockMap.get(el);
			if (prev != null) {
				clearInterval(prev);
				_clockMap.delete(el);
			}
		}
	};
	
})(window.SNW);
