// =========================================================
// 소스명   : 999.app.js
// 레이어   : Layer 5 (부트스트랩)
// 모듈명   : SNW_BOOT (앱 부트스트랩)
// ---------------------------------------------------------
// 기능 요약:
//  - SNW.UI.modal(공통 모달), SNW.Banner, SNW.UploadManager(헤더 진행 표시)
//  - window.SNW_BOOT — 오프라인 대기 가드(SNW.Offline.ready), i18n·레벨 적용, 연결 상태·마지막 갱신·언어·사이드바 바인딩
//  - WsManager·StoreBridge·NowPlaying 시작, 헤더 시계, Router.init, 온보딩 지연 시작
// 관련 문서:
//  - SPEC §5.8 · FLOW §11.2
// =========================================================
window.SNW = window.SNW || {};
(function (SNW) {
    'use strict';

    // [P0-5] 모달
    SNW.UI = SNW.UI || {};
    let _modalCloseTimer = null;
    let _modalOpenRaf = null;
    SNW.UI.modal = function (title, contentEl, onConfirm, onCancel, opts) {
        opts = opts || {};
        if (_modalCloseTimer) {
            clearTimeout(_modalCloseTimer);
            _modalCloseTimer = null;
        }
        if (_modalOpenRaf) {
            cancelAnimationFrame(_modalOpenRaf);
            _modalOpenRaf = null;
        }
        let overlay = document.getElementById('snw-modal-overlay');
        if (!overlay) {
            overlay = document.createElement('div');
            overlay.id = 'snw-modal-overlay';
            overlay.className = 'snw-modal-overlay';
            document.body.appendChild(overlay);
        }
        overlay.innerHTML = '';
        overlay.style.display = 'flex';
        overlay.classList.remove('is-open');

        const box = document.createElement('div');
        box.className = 'snw-modal-box';
        if (opts.width) box.style.maxWidth = opts.width;

        const h = document.createElement('h3');
        h.className = 'snw-modal-title';
        h.textContent = title;
        box.appendChild(h);

        const body = document.createElement('div');
        body.className = 'snw-modal-body';
        if (contentEl) body.appendChild(contentEl);
        box.appendChild(body);

        // ======================================================
        // [N-18] 리스너 참조 보관 → close()에서 반드시 제거 (이벤트 누수 방지)
        // ======================================================
        let closed = false;
        let _onEsc = null;
        let _onOverlayClick = null;

        const close = (confirmed) => {
            if (closed) return;
            closed = true;

            if (_modalOpenRaf) {
                cancelAnimationFrame(_modalOpenRaf);
                _modalOpenRaf = null;
            }
            if (_onEsc) document.removeEventListener('keydown', _onEsc);
            if (_onOverlayClick) overlay.removeEventListener('click', _onOverlayClick);
            _onEsc = null;
            _onOverlayClick = null;

            overlay.classList.remove('is-open');
            _modalCloseTimer = setTimeout(() => {
                _modalCloseTimer = null;
                overlay.innerHTML = '';
                overlay.style.display = 'none';
                if (!confirmed && typeof onCancel === 'function') {
                    try { onCancel(); } catch (e) { }
                }
            }, 150);
        };

        _onEsc = (e) => { if (e.key === 'Escape') close(false); };
        document.addEventListener('keydown', _onEsc);

        _onOverlayClick = (e) => { if (e.target === overlay) close(false); };
        overlay.addEventListener('click', _onOverlayClick);

        const actions = document.createElement('div');
        actions.className = 'snw-modal-actions';

        if (!opts.hideCancel) {
            const btnCancel = document.createElement('button');
            btnCancel.className = 'snw-btn';
            btnCancel.textContent = opts.cancelLabel || SNW.I18n.t('common.cancel');
            btnCancel.onclick = () => close(false);
            actions.appendChild(btnCancel);
        }

        if (!opts.hideOk) {
            const btnOk = document.createElement('button');
            btnOk.className = 'snw-btn snw-btn-primary';
            btnOk.textContent = opts.okLabel || SNW.I18n.t('common.ok');
            btnOk.onclick = async () => {
                if (typeof onConfirm !== 'function') { close(true); return; }
                btnOk.disabled = true;
                try {
                    const ok = await onConfirm();
                    if (ok !== false) close(true);
                } catch (e) { } finally { btnOk.disabled = false; }
            };
            actions.appendChild(btnOk);
        }
        box.appendChild(actions);
        overlay.appendChild(box);
        _modalOpenRaf = requestAnimationFrame(() => {
            _modalOpenRaf = null;
            if (!closed) overlay.classList.add('is-open');
        });
        return { close: () => close(false) };
    };

    // [O-1/O-5/O-17] 배너
    SNW.Banner = {
        _current: null,
        show(config) {
            this.hide();
            const host = document.getElementById('snw-main');
            if (!host) return;
            const banner = document.createElement('div');
            banner.className = `snw-banner snw-banner--${config.level || 'info'}`;
            banner.dataset.bannerId = config.id || '';
            const text = document.createElement('span');
            text.className = 'snw-banner__text';
            text.textContent = config.text;
            banner.appendChild(text);
            (config.actions || []).forEach(act => {
                const btn = document.createElement('button');
                btn.className = 'snw-btn snw-btn--sm';
                btn.textContent = act.label;
                btn.onclick = act.onClick;
                banner.appendChild(btn);
            });
            host.insertBefore(banner, host.firstChild);
            this._current = banner;
        },
        hide() { if (this._current) { this._current.remove(); this._current = null; } },
        update(id, config) {
            if (this._current && this._current.dataset.bannerId === id) {
                const t = this._current.querySelector('.snw-banner__text');
                if (t && config.text) t.textContent = config.text;
            } else { this.show(config); }
        }
    };

    // [O-10] 업로드 매니저
    SNW.UploadManager = {
        _tasks: {},
        start(taskId, kind, file, onProgress) {
            if (this._tasks[taskId]) return Promise.reject(new Error('Already in progress'));
            const task = { id: taskId, kind, filename: file.name, progress: 0, status: 'uploading' };
            this._tasks[taskId] = task;
            this._renderHeaderIndicator();
            const apiMethod = kind === 'firmware' ? 'uploadFirmware' : 'uploadFile';
            const promise = SNW.Api[apiMethod](file, (pct) => {
                task.progress = pct;
                if (onProgress) onProgress(pct);
                this._renderHeaderIndicator();
            }).then(res => {
                task.status = 'done';
                SNW.ToastUtil.success(kind === 'firmware' ? SNW.I18n.t('firmware.otaSuccess') : SNW.I18n.t('msg.saveSuccess'));
                setTimeout(() => this._remove(taskId), 3000);
                return res;
            }).catch(err => {
                task.status = 'error';
                SNW.ErrorHandler.handle(err, `upload.${kind}`);
                setTimeout(() => this._remove(taskId), 5000);
                throw err;
            });
            task.promise = promise;
            return promise;
        },
        isUploading() { return Object.values(this._tasks).some(t => t.status === 'uploading'); },
        _remove(taskId) { delete this._tasks[taskId]; this._renderHeaderIndicator(); },
        _renderHeaderIndicator() {
            const tasks = Object.values(this._tasks).filter(t => t.status === 'uploading');
            let indicator = document.getElementById('upload-indicator');
            if (tasks.length === 0) { if (indicator) indicator.remove(); return; }
            if (!indicator) {
                indicator = document.createElement('div');
                indicator.id = 'upload-indicator';
                indicator.className = 'snw-upload-indicator';
                document.body.appendChild(indicator);
            }
            const task = tasks[0];
            indicator.innerHTML = `
                <div class="snw-upload-indicator__label">
                    ${SNW.DomUtil ? SNW.DomUtil.escape(task.filename) : task.filename} (${Math.round(task.progress * 100)}%)
                </div>
                <div class="snw-upload-indicator__bar"><div style="width:${task.progress * 100}%"></div></div>
            `;
        }
    };

    function _bindConnectionStatus() {
        const dot = document.getElementById('conn-status');
        const footerStat = document.getElementById('footer-status');
        let reconnectBanner = document.getElementById('snw-reconnect-overlay');

        // [수정 1] _bindConnectionStatus() 내부 (라인 172 부근)
        const render = (conn) => {
            const isConn = (conn === 'online' || conn === 'connected');
            if (dot) {
                dot.className = 'snw-status-dot snw-status-dot--' + conn;
                dot.title = SNW.I18n.t('footer.' + conn);
            }
            if (footerStat) footerStat.textContent = SNW.I18n.t('footer.' + conn);

            // [Stage 5] wsConnected === false 재연결 오버레이
            if (!isConn && !window.SNW_OFFLINE) {
                if (!reconnectBanner) {
                    reconnectBanner = document.createElement('div');
                    reconnectBanner.id = 'snw-reconnect-overlay';
                    reconnectBanner.className = 'snw-reconnect-overlay';
                    reconnectBanner.innerHTML = `
                        <div class="snw-reconnect-box">
                            <span class="snw-spinner"></span>
                            <span>${SNW.I18n.t('reconnect.body')}</span>
                        </div>
                    `;
                    document.body.appendChild(reconnectBanner);
                }
                reconnectBanner.style.display = 'flex';
            } else {
                if (reconnectBanner) reconnectBanner.style.display = 'none';
            }
        };

        SNW.Store.watch('connection', render);
        render(SNW.Store.get().connection);
    }

    function _bindLastUpdate() {
        const el = document.getElementById('footer-lastUpdate');
        if (!el) return;
        const render = (ms) => {
            if (!ms) { el.textContent = '-'; return; }
            const sec = Math.round((Date.now() - ms) / 1000);
            el.textContent = sec < 1 ? '0.0s' : `${sec}s`;
        };
        SNW.Store.watch('lastUpdateMs', render);
        setInterval(() => render(SNW.Store.get().lastUpdateMs), 1000);
    }

    function _bindLangToggle() {
        const btn = document.getElementById('btn-lang');
        if (!btn) return;
        btn.onclick = () => {
            const cur = SNW.I18n.getLang();
            SNW.I18n.setLang(cur === 'ko' ? 'en' : 'ko');
            SNW.I18n.applyTo(document);
        };
    }

    // =========================================================
    // [최종] 사이드바 완벽 제어
    //  - hidden 속성 사용 안 함 (CSS !important 충돌 방지)
    //  - 인라인 스타일 강제 초기화
    //  - ESC / 외부 클릭 / 오버레이 클릭 모두 지원
    // =========================================================
    function _bindSidebarToggle() {
        const btn = document.getElementById('btn-menu');
        const sidebar = document.getElementById('snw-sidebar');
        const overlay = document.getElementById('snw-sidebar-overlay');
        if (!btn || !sidebar) return;

        // ★ 인라인 스타일 강제 초기화 (P010 번들의 hidden/display 간섭 무력화)
        sidebar.removeAttribute('hidden');
        sidebar.style.display = '';

        // 데스크톱 환경(≥1024px)에서는 기본으로 사이드바 열림 상태 활성화 (☰ 버튼으로 언제든지 토글 가능)
        if (window.innerWidth >= 1024) {
            document.body.classList.add('snw-sidebar-open');
        }

        // 1. ☰ 버튼 토글 (모든 해상도 지원)
        btn.onclick = (e) => {
            e.preventDefault();
            e.stopPropagation();
            sidebar.style.display = '';   // 인라인 스타일 재차 초기화
            document.body.classList.toggle('snw-sidebar-open');
        };

        // 2. 오버레이 클릭/터치 닫기
        if (overlay) {
            const closeOverlay = (e) => {
                e.preventDefault();
                e.stopPropagation();
                document.body.classList.remove('snw-sidebar-open');
            };
            overlay.onclick = closeOverlay;
            overlay.ontouchstart = closeOverlay;
        }

        // 3. 사이드바 내부 링크 클릭 시 닫기 (모바일/태블릿에서만)
        sidebar.onclick = (e) => {
            if (e.target.closest('a') && window.innerWidth < 1024) {
                document.body.classList.remove('snw-sidebar-open');
            }
        };

        // 4. 외부 영역 클릭 시 닫기 (모바일/태블릿에서만)
        document.addEventListener('click', (e) => {
            if (window.innerWidth >= 1024) return;
            if (!document.body.classList.contains('snw-sidebar-open')) return;
            if (sidebar.contains(e.target)) return;
            if (btn.contains(e.target)) return;
            document.body.classList.remove('snw-sidebar-open');
        });

        // 5. ESC 키 닫기
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && document.body.classList.contains('snw-sidebar-open')) {
                document.body.classList.remove('snw-sidebar-open');
            }
        });
    }

    window.SNW_BOOT = async function () {
        if (window.SNW_BOOT_CALLED) return;
        window.SNW_BOOT_CALLED = true;

        try {
            if (window.SNW_OFFLINE) {
                let waitCount = 0;
                while ((!SNW.Offline || !SNW.Offline.ready) && waitCount < 60) {
                    await new Promise(r => setTimeout(r, 50));
                    waitCount++;
                }
                if (SNW.Offline) {
                    if (SNW.Offline.ready) await SNW.Offline.ready;
                    // [참고] ensureApi()는 998.offline_0204.js 모듈 로드 시(:1397) 및 DOMContentLoaded(:1429)에서 실행됨.
                    //  - SNW_BOOT은 DOMContentLoaded 이후이므로 이 시점에 오프라인 mock이 이미 적용됨
                    //  - 중복 호출 제거 (040.api.js 로드 후 재정의는 DOMContentLoaded에서 보장)
                    if (typeof SNW.Offline.stubWs === 'function') SNW.Offline.stubWs();
                }
                if (typeof SNW.LevelUtil !== 'undefined') {
                    SNW.LevelUtil.current = () => 'L4';
                    SNW.LevelUtil.atLeast = () => true;
                }
            }

            SNW.I18n.applyTo(document);
            if (typeof SNW.LevelUtil !== 'undefined' && SNW.LevelUtil.applyTo) {
                SNW.LevelUtil.applyTo(document.body);
            }

            _bindConnectionStatus();
            _bindLastUpdate();
            _bindSidebarToggle();
            SNW.WsManager.initByLevel();
            SNW.StoreBridge.start();
            _bindLangToggle();
            if (SNW.NowPlaying && typeof SNW.NowPlaying.init === 'function') {
                SNW.NowPlaying.init();
            }

            // [수정 2] SNW_BOOT() 내부 (SNW.Router.init() 직전, 라인 305 부근)
            const clockEl = document.getElementById('header-clock');
            if (clockEl && SNW.TimeUtil && typeof SNW.TimeUtil.startClock === 'function') {
                SNW.TimeUtil.startClock(clockEl, () => (SNW.Store && SNW.Store.get().time) || { hour: -1, min: -1 });
            }

            SNW.Router.init();
            SNW.LogUtil.info('App bootstrap complete');

            // [Stage 7] 첫 방문 온보딩 4단계
            setTimeout(() => {
                if (SNW.Onboarding && typeof SNW.Onboarding.start === 'function') {
                    SNW.Onboarding.start();
                }
            }, 500);
        } catch (e) {
            SNW.LogUtil.error('bootstrap failed', e);
        }
    };

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', () => { window.SNW_BOOT(); });
    } else {
        window.SNW_BOOT();
    }

    // [U-B8] 야간 자동 감광 비활성화 (body filter로 인한 색상 왜곡 및 fixed z-order 깨짐 방지)
    document.body.classList.remove('snw-night-mode');

})(window.SNW);
