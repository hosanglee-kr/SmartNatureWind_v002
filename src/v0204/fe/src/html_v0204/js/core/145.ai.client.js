// =========================================================
// 소스명   : 145.ai.client.js
// 레이어   : Layer 3 (코어 UI / AI 통신 클라이언트)
// 모듈명   : SNW.AIClient (Gemini REST 클라이언트)
// ---------------------------------------------------------
// 기능 요약:
//  - send(message, history, opts): SNW.Api.gemini 호출(최근 이력 6개, 진행 중 요청 병합)
//  - loadHistory() / saveHistory() / clearHistory(): localStorage 대화 이력(최대 20)
// 관련 문서:
//  - API §7.1 · FLOW §13.1
// =========================================================
window.SNW = window.SNW || {};
(function(SNW) {
	'use strict';

	const HISTORY_MAX = 20;
	const STORAGE_KEY = (SNW.CFG && SNW.CFG.LS_KEY && SNW.CFG.LS_KEY.AI_HISTORY) || 'snw.ai.history';

	const _cache = new Map();
	let _pendingPromise = null;

	SNW.AIClient = {
		loadHistory() {
			try {
				const s = localStorage.getItem(STORAGE_KEY);
				return s ? JSON.parse(s).slice(-HISTORY_MAX) : [];
			} catch {
				return [];
			}
		},

		saveHistory(hist) {
			try {
				if (!Array.isArray(hist)) return;
				localStorage.setItem(STORAGE_KEY, JSON.stringify(hist.slice(-HISTORY_MAX)));
			} catch {}
		},

		clearHistory() {
			try {
				localStorage.removeItem(STORAGE_KEY);
				_cache.clear();
			} catch {}
		},

		async send(message, history = [], opts = {}) {
			const text = (message || '').trim();
			if (!text) return null;

			const lang = opts.lang || 'ko';
			const voiceMode = !!opts.voiceMode;

			if (_pendingPromise) return _pendingPromise;

			_pendingPromise = (async () => {
				try {
					const body = {
						message: text,
						history: history.slice(-6),
						lang: lang,
						voiceMode: voiceMode
					};
					return await SNW.Api.gemini(body);
				} finally {
					_pendingPromise = null;
				}
			})();

			return _pendingPromise;
		}
	};
})(window.SNW);

