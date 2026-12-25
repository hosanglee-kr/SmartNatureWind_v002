// =========================================================
// 소스명   : 032.util.log.js
// 레이어   : Layer 1 (유틸) — SNW.CFG 참조 (디버그 플래그)
// 모듈명   : SNW.LogUtil (콘솔 로그)
// ---------------------------------------------------------
// 기능 요약:
//  - debug() / info() / warn() / error(): [SNW] 접두 콘솔 출력, debug는 localStorage 디버그 플래그일 때만
// 관련 문서:
//  - (없음)
// =========================================================
window.SNW = window.SNW || {};
(function(SNW) {
	'use strict';
	
	const PREFIX = '[SNW]';
	
	function isDebug() {
		try {
			return localStorage.getItem(SNW.CFG.LS_KEY.DEBUG) === '1';
		} catch { return false; }
	}
	
	SNW.LogUtil = {
		debug(...a) { if (isDebug()) console.debug(PREFIX, ...a); },
		info(...a) { console.info(PREFIX, ...a); },
		warn(...a) { console.warn(PREFIX, ...a); },
		error(...a) { console.error(PREFIX, ...a); }
	};
	
})(window.SNW);
