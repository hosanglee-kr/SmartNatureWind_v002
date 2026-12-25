// =========================================================
// 소스명   : e2e_ui_browser_check_0204.cjs
// 분류     : 시험
// 모듈명   : 웹 UI E2E 점검(Playwright, PC·안드로이드)
// ---------------------------------------------------------
// 기능 요약:
//  - 데스크톱 대화면·안드로이드(모바일 반응형)에서 렌더링, 레이아웃 규약, 대시보드 3탭 전환·인터랙션, 터치 타깃, 콘솔 에러 점검
//  - (기본) 원본 모드: fe/src 정적 서빙 + index.html?offline=1(오프라인 어댑터), 24항목
//  - --dist: 배포본 모드 — mock_api_0204.py --dist(fe/dist 전용) + index.html?prod,
//    24항목 + 배포본 전용 4항목(gzip 번들·4xx 0건·미구현 API 0건·오프라인 비활성)
//  - --online: Mock API 세션 FSM·상태 경합 회귀·설정 저장 유지·fault 409/503·reset 시나리오
//    (미구현 라우트 허용 목록 fixtures/online_unmocked_allow_0204.json, --dist 병용 가능)
//  - 산출물: src/v0204/tools/.tmp/run_<ts>_e2e_{src|dist|online}/ → latest_e2e_*/ (tool_common_0204.cjs)
// 관련 문서:
//  - TEST_PLAN §1.3 · TEST_PLAN §3.1 · FLOW §14
// 사용:
//  node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs [--dist] [--online]
//  node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs [--port N] [--headless|--no-headless] [--report-dir DIR]
// =========================================================

const http = require('http');
const fs = require('fs');
const path = require('path');
const { execSync, spawn } = require('child_process');
const tc = require('../lib/tool_common_0204.cjs');

// 1. Playwright 모듈 로드 (로컬 tools/node_modules → 글로벌 npm root)
let playwright;
try {
    playwright = require('playwright');
} catch {
    try {
        const globalRoot = execSync('npm root -g', { encoding: 'utf-8' }).trim();
        playwright = require(path.join(globalRoot, 'playwright'));
    } catch {
        console.error('[ERROR] Playwright 패키지를 찾을 수 없습니다. (cd src/v0204/tools && npm ci 또는 npm i -g playwright)');
        process.exit(1);
    }
}
const { chromium, devices } = playwright;

// 0. CLI 인자
function parseArgs(argv) {
    const a = { dist: false, online: false, port: undefined, headless: undefined, reportDir: undefined };
    for (let i = 0; i < argv.length; i++) {
        const k = argv[i];
        if (k === '--dist') a.dist = true;
        else if (k === '--online') a.online = true;
        else if (k === '--port') a.port = parseInt(argv[++i], 10);
        else if (k === '--headless') a.headless = true;
        else if (k === '--no-headless') a.headless = false;
        else if (k === '--report-dir') a.reportDir = argv[++i];
        else { console.error(`[ERROR] 알 수 없는 인자: ${k}`); process.exit(2); }
    }
    return a;
}
const ARGS = parseArgs(process.argv.slice(2));
const CFG = tc.loadToolConfig({ ports: { e2e_static: ARGS.port }, e2e: { headless: ARGS.headless } });

// 경로 설정
const REPO_ROOT = CFG._repo;
const HTML_DIR = path.join(REPO_ROOT, CFG.paths.fe_src_html);
const DIST_HTML_DIR = path.join(REPO_ROOT, CFG.paths.fe_dist_html);
const JSON_DIR = path.join(REPO_ROOT, CFG.paths.fe_src_json);
const RUN_KIND = ARGS.online ? 'e2e_online' : (ARGS.dist ? 'e2e_dist' : 'e2e_src');
const RUN = ARGS.reportDir ? null : tc.createRunDir(RUN_KIND, CFG);
// --online 미구현 라우트 허용 목록 (FE가 호출하지만 D-4 범위 밖이라 모사하지 않는 경로)
const ONLINE_UNMOCKED_ALLOW = JSON.parse(fs.readFileSync(path.join(__dirname, 'fixtures', 'online_unmocked_allow_0204.json'), 'utf8')).allow;
const REPORT_DIR = ARGS.reportDir ? path.resolve(ARGS.reportDir) : RUN.path;

// 2-A. --dist / --online: Mock API 서버 자식 프로세스 기동 (--dist 이면 배포본 전용 서빙)
function startMockServer(dist = true) {
    const py = process.env.PYTHON || (process.platform === 'win32' ? 'python' : 'python3');
    const script = path.join(__dirname, 'mock_api_0204.py');
    const port = CFG.ports.e2e_static || 0;
    // stdin 파이프 유지: 부모(본 스크립트)가 어떤 이유로 종료돼도 파이프가 닫혀 Mock 이 스스로 종료 (--exit-on-stdin-eof)
    const child = spawn(py, [script, ...(dist ? ['--dist'] : []), '--port', String(port), '--exit-on-stdin-eof'], { cwd: REPO_ROOT, stdio: ['pipe', 'pipe', 'pipe'] });
    let stderr = '';
    child.stderr.on('data', (d) => { stderr += d.toString(); });
    return new Promise((resolve, reject) => {
        const timer = setTimeout(() => { child.kill(); reject(new Error(`Mock 서버 기동 타임아웃\n${stderr}`)); }, CFG.timeouts_ms.server_ready);
        child.stdout.on('data', (d) => {
            const m = /MOCK_READY (http:\/\/\S+)/.exec(d.toString());
            if (m) { clearTimeout(timer); resolve({ baseUrl: m[1], close: () => { try { child.stdin.end(); } catch (_) { /* noop */ } child.kill(); } }); }
        });
        child.on('exit', (code) => { clearTimeout(timer); reject(new Error(`Mock 서버 종료 (code=${code})\n${stderr}`)); });
    });
}

// 2-B. 원본 모드: 경량 임베디드 정적 웹 서버 (LittleFS 시뮬레이션)
function startStaticServer(preferredPort = 0) {
    const mimeTypes = {
        '.html': 'text/html; charset=utf-8',
        '.js': 'application/javascript; charset=utf-8',
        '.css': 'text/css; charset=utf-8',
        '.json': 'application/json; charset=utf-8',
        '.png': 'image/png',
        '.svg': 'image/svg+xml',
        '.ico': 'image/x-icon'
    };

    return new Promise((resolve, reject) => {
        const server = http.createServer((req, res) => {
            let uri = req.url.split('?')[0];
            let filePath = '';
            let isGzip = false;
            let effectiveExt = '';

            if (uri.startsWith('/json/')) {
                filePath = path.join(JSON_DIR, uri.replace('/json/', ''));
            } else {
                if (uri === '/' || uri === '') uri = '/index.html';
                filePath = path.join(HTML_DIR, uri);

                // .gz 요청 처리 (LittleFS / Nginx 시뮬레이션)
                if (!fs.existsSync(filePath) && uri.endsWith('.gz')) {
                    const uncompressedPath = path.join(HTML_DIR, uri.slice(0, -3));
                    const distGzPath = path.join(DIST_HTML_DIR, uri);
                    if (fs.existsSync(uncompressedPath)) {
                        filePath = uncompressedPath;
                    } else if (fs.existsSync(distGzPath)) {
                        filePath = distGzPath;
                        isGzip = true;
                    }
                } else if (fs.existsSync(filePath) && uri.endsWith('.gz')) {
                    isGzip = true;
                }
            }

            if (!fs.existsSync(filePath)) {
                res.writeHead(404, { 'Content-Type': 'text/plain' });
                res.end('Not Found: ' + uri);
                return;
            }

            const cleanPath = isGzip ? filePath.slice(0, -3) : filePath;
            const ext = path.extname(cleanPath);
            const contentType = mimeTypes[ext] || 'application/octet-stream';

            const headers = { 'Content-Type': contentType };
            if (isGzip) {
                headers['Content-Encoding'] = 'gzip';
            }

            res.writeHead(200, headers);
            fs.createReadStream(filePath).pipe(res);
        });

        tc.listenFree(server, preferredPort, CFG.ports.fallback_base)
            .then((port) => resolve({ baseUrl: `http://127.0.0.1:${port}`, close: () => server.close() }))
            .catch(reject);
    });
}

// 3. 메인 E2E 검증 러너
async function runE2EUIInspection() {
    console.log('================================================================');
    const modeLabel = ARGS.online ? `온라인 --online (Mock FSM, ${ARGS.dist ? '배포본' : '원본'})` : (ARGS.dist ? '배포본 --dist' : '원본');
    console.log(` 🌐 Smart Nature Wind v0204 — PC & 안드로이드 브라우저 UI 정밀 점검 [${modeLabel}]`);
    console.log('================================================================');

    fs.mkdirSync(REPORT_DIR, { recursive: true });

    let srv;
    try {
        srv = ARGS.online ? await startMockServer(ARGS.dist)
            : ARGS.dist ? await startMockServer(true) : await startStaticServer(CFG.ports.e2e_static || 0);
    } catch (e) {
        console.error('[ERROR] 서버 기동 실패:', e.message);
        process.exit(1);
    }
    const ENTRY_URL = (ARGS.dist || ARGS.online) ? `${srv.baseUrl}/index.html?prod` : `${srv.baseUrl}/index.html?offline=1`;
    console.log(`[Server] ${(ARGS.dist || ARGS.online) ? 'Mock API' : '정적 서버'} 기동 완료: ${srv.baseUrl} → ${ENTRY_URL}`);

    const browser = await chromium.launch({ headless: CFG.e2e.headless });
    let totalChecks = 0;
    let passedChecks = 0;
    let failedChecks = 0;

    function record(name, pass, detail = '') {
        totalChecks++;
        if (pass) {
            passedChecks++;
            console.log(`  ✅ [PASS] ${name} ${detail ? `(${detail})` : ''}`);
        } else {
            failedChecks++;
            console.log(`  ❌ [FAIL] ${name} ${detail ? `(${detail})` : ''}`);
        }
    }

    try {
        if (ARGS.online) {
            await runOnlineScenarios(browser, srv, ENTRY_URL, record);
        } else {
        // -------------------------------------------------------------
        // [검증 1] PC 데스크톱 대화면 환경 (Viewport: 1280 × 800)
        // -------------------------------------------------------------
        console.log('\n🖥️  [1] PC 데스크톱 환경 점검 (1280 × 800, ADR-10 영구 사이드바)');
        console.log('----------------------------------------------------------------');

        const deskCtx = await browser.newContext({
            viewport: { width: 1280, height: 800 },
            userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36'
        });
        const deskPage = await deskCtx.newPage();
        await deskPage.addInitScript(() => {
            localStorage.setItem('snw.onboarded', '1');
            localStorage.setItem('snw.level', 'L2');
        });

        const deskErrors = [];
        deskPage.on('console', msg => { if (msg.type() === 'error') deskErrors.push(msg.text()); });
        deskPage.on('pageerror', err => deskErrors.push(err.message));
        const gzResponses = [];
        const httpErrors = [];
        deskPage.on('response', (r) => {
            const u = new URL(r.url());
            if (u.pathname.endsWith('.gz')) gzResponses.push({ path: u.pathname, status: r.status(), enc: r.headers()['content-encoding'] || '' });
            if (r.status() >= 400) httpErrors.push(`${r.status()} ${u.pathname}`);
        });

        await deskPage.goto(ENTRY_URL, { waitUntil: 'networkidle' });
        await deskPage.waitForTimeout(600);

        if (ARGS.dist) {
            // [배포본 전용] D-1) 번들 5종 gzip 서빙  D-2) 4xx/5xx 0건  D-3) 미구현 API 0건  D-4) 오프라인 어댑터 비활성
            const okGz = gzResponses.filter((g) => g.status === 200 && g.enc === 'gzip');
            record('[dist] 번들 5종 gzip 서빙 (Content-Encoding: gzip)', okGz.length >= 5, `${okGz.length}/5 — ${okGz.map((g) => path.basename(g.path)).join(', ')}`);
            record('[dist] HTTP 4xx/5xx 응답 0건 (원본 폴백 없음)', httpErrors.length === 0, httpErrors.slice(0, 5).join(', ') || '0건');
            const unmocked = await (await fetch(`${srv.baseUrl}/api/mock/unmocked`)).json();
            record('[dist] 미구현 Mock API 호출 0건', Object.keys(unmocked).length === 0, JSON.stringify(unmocked));
            const offlineOff = await deskPage.evaluate(() => window.SNW_OFFLINE === false && !(window.SNW && SNW.Offline && SNW.Offline.active));
            record('[dist] 온라인 경로 구동 (SNW_OFFLINE=false, 오프라인 어댑터 비활성)', offlineOff);
        }

        // 1-1) ADR-10 데스크톱 영구 사이드바 상시 노출 & 햄버거 메뉴 은닉
        const deskSidebar = await deskPage.locator('#snw-sidebar').isVisible();
        record('ADR-10 데스크톱 사이드바 상시 2열 고정', deskSidebar);

        const deskBtnMenu = await deskPage.locator('#btn-menu').isVisible();
        record('데스크톱 햄버거 메뉴 은닉 (display: none)', !deskBtnMenu);

        // 1-2) 하단 모바일 탭 바 은닉
        const deskBottomNav = await deskPage.locator('#mobile-bottom-nav').isVisible();
        record('하단 모바일 탭 바 은닉 (display: none)', !deskBottomNav);

        // 1-3) 대시보드 3탭 버튼 및 9종 시나리오 그리드
        const scenarioCards = await deskPage.locator('.snw-scenario-card').count();
        record('홈 9종(3×3) 원터치 시나리오 카드 렌더링', scenarioCards === 9, `${scenarioCards}/9개`);

        const tabsCount = await deskPage.locator('[data-dash-tab]').count();
        record('대시보드 3탭 버튼 존재 (제어/환경/프리셋)', tabsCount === 3, `${tabsCount}/3개`);

        const isCtrlActive = await deskPage.locator('[data-dash-tab="control"]').getAttribute('class');
        record('기본 활성 탭 [🎛️ 제어]', (isCtrlActive || '').includes('is-active'));

        const quickTimerBtn = await deskPage.locator('[data-action="timer-quick"]').count();
        record('Now Playing 인라인 ⏱️ 퀵 타이머 버튼 탑재', quickTimerBtn > 0);

        // 1-4) [🌡️ 환경] 탭 전환 및 Comfort 자동 모드 UI 점검
        await deskPage.click('[data-dash-tab="env"]');
        await deskPage.waitForTimeout(300);
        const isEnvVisible = await deskPage.locator('[data-dash-content="env"]').isVisible();
        const hasAutoComfortBox = await deskPage.locator('[data-slot="auto-comfort-box"]').isVisible();
        record('[환경] 탭 전환 및 Comfort 자동모드 토글 박스 표시', isEnvVisible && hasAutoComfortBox);

        // 1-4b) [0204_020 REQ-07] 홈 상태 칸 습도(/state humidity)·불쾌지수(/comfort di)가 "--"가 아님
        // /comfort 조회(대시보드 _refreshContext, 10초 주기)가 끝날 때까지 최대 12초 기다린다(첫 조회를 놓친 경우 다음 주기까지)
        await deskPage.waitForFunction(() => {
            const el = document.querySelector('[data-slot="sensors-summary"]');
            return el && /DI\):\s*\d/.test(el.innerText);
        }, null, { timeout: 12000 }).catch(() => {});
        const senText = (await deskPage.locator('[data-slot="sensors-summary"]').innerText().catch(() => '')) || '';
        const humOk = /습도:\s*\d+%/.test(senText);
        const diOk = /DI\):\s*\d+(\.\d)?/.test(senText);
        const diDiag = (humOk && diOk) ? '' : await deskPage.evaluate(async () => {
            try { const c = await SNW.Api.getComfort(); return ` getComfort.di=${c && c.di} offline=${!!window.SNW_OFFLINE}`; }
            catch (e) { return ` getComfort 오류=${e && (e.status || e.message)}`; }
        });
        record('[환경] 습도·불쾌지수 표시 ("--" 아님)', humOk && diOk, senText.replace(/\s+/g, ' ').slice(0, 120) + diDiag);

        // 1-5) [🌿 프리셋] 탭 전환 및 10대 자연풍 프리셋 그리드 지연 렌더링
        await deskPage.click('[data-dash-tab="preset"]');
        await deskPage.waitForTimeout(400);
        const isPresetVisible = await deskPage.locator('[data-dash-content="preset"]').isVisible();
        const presetCards = await deskPage.locator('[data-slot="presets"] .snw-playlist-card, [data-slot="presets"] .snw-preset-btn, [data-slot="presets"] button').count();
        record('[프리셋] 탭 전환 및 프리셋 그리드 렌더링', isPresetVisible && presetCards >= 8, `${presetCards}개 카드`);

        // 1-6) 사이드바 라우터 전환 시 사이드바 상시 유지 확인
        await deskPage.click('#snw-sidebar a[href="#/ai"]');
        await deskPage.waitForTimeout(300);
        const isAiPage = deskPage.url().includes('#/ai');
        const isSidebarStillThere = await deskPage.locator('#snw-sidebar').isVisible();
        record('페이지 이동 후에도 데스크톱 사이드바 유지 (영구 고정)', isAiPage && isSidebarStillThere);

        // 1-6b) [0204_020 REQ-08] Wi-Fi 화면 NTP 입력란이 응답 루트 timeCfg 값을 보여 줌 (기본값과 다른 값으로 확인)
        await deskPage.evaluate(() => {
            const orig = SNW.Api.getSystem.bind(SNW.Api);
            SNW.Api.getSystem = async (...a) => {
                const d = await orig(...a);
                return Object.assign({}, d, { timeCfg: Object.assign({}, (d && d.timeCfg) || {}, { ntpServer: 'e2e.ntp.example' }) });
            };
            // 배포본 모드는 기본 레벨이 L3 미만일 수 있다 → 이 점검에서만 L4로 올리고 새로고침 없이 이동
            window.__e2ePrevLevel = SNW.LevelUtil ? SNW.LevelUtil.current() : null;
            if (SNW.LevelUtil && !SNW.LevelUtil.atLeast('L3')) SNW.LevelUtil.set('L4', { reload: false });
            location.hash = '#/settings/network';
        });
        await deskPage.waitForSelector('#ntp-server', { timeout: 5000 }).catch(() => {});
        const ntpVal = await deskPage.locator('#ntp-server').inputValue().catch(() => '');
        const ntpDiag = ntpVal ? '' : await deskPage.evaluate(() => {
            const slot = document.querySelector('[data-slot="time-config"]');
            return ` hash=${location.hash} slot=${slot ? (slot.innerHTML.trim().slice(0, 60) || '(빈 칸)') : '없음'}`;
        });
        record('Wi-Fi 화면 NTP 서버 = 응답 timeCfg 값', ntpVal === 'e2e.ntp.example', (ntpVal || '(없음)') + ntpDiag);
        await deskPage.evaluate(() => {
            if (SNW.LevelUtil && window.__e2ePrevLevel && SNW.LevelUtil.current() !== window.__e2ePrevLevel) {
                SNW.LevelUtil.set(window.__e2ePrevLevel, { reload: false });
            }
        });

        // 복귀 및 스크린샷 (Fresh Start #/home)
        await deskPage.click('#snw-sidebar a[href="#/home"]');
        await deskPage.waitForTimeout(300);

        record('PC 콘솔 에러 0건 (Clean)', deskErrors.length === 0, `${deskErrors.length}건`);
        const deskScreenshotPath = path.join(REPORT_DIR, 'screenshot_desktop.png');
        await deskPage.screenshot({ path: deskScreenshotPath });
        console.log(`  📸 데스크톱 스크린샷: ${deskScreenshotPath}`);

        // -------------------------------------------------------------
        // [검증 2] 안드로이드 모바일 환경 (Pixel 7 / 412 × 915 Touch)
        // -------------------------------------------------------------
        console.log('\n📱  [2] 안드로이드 모바일 환경 점검 (Pixel 7, 412 × 915, 터치 네비게이션)');
        console.log('----------------------------------------------------------------');

        const mobCtx = await browser.newContext({
            ...devices['Pixel 7'],
            viewport: { width: 412, height: 915 }
        });
        const mobPage = await mobCtx.newPage();
        await mobPage.addInitScript(() => {
            localStorage.setItem('snw.onboarded', '1');
            localStorage.setItem('snw.level', 'L2');
        });

        const mobErrors = [];
        mobPage.on('console', msg => { if (msg.type() === 'error') mobErrors.push(msg.text()); });
        mobPage.on('pageerror', err => mobErrors.push(err.message));

        await mobPage.goto(ENTRY_URL, { waitUntil: 'networkidle' });
        await mobPage.waitForTimeout(600);

        // 2-1) 모바일 하단 5개 탭 바 (Material Design 표준)
        const mobBottomNav = await mobPage.locator('#mobile-bottom-nav').isVisible();
        const mobNavCount = await mobPage.locator('#mobile-bottom-nav .snw-bottom-nav__item').count();
        record('모바일 하단 탭 바 표시 및 5개 탭 표준 규격', mobBottomNav && mobNavCount === 5, `${mobNavCount}/5개`);

        const navBox = await mobPage.locator('#mobile-bottom-nav').boundingBox();
        const navHeightOk = navBox && navBox.height >= 50;
        record('하단 탭 바 터치 권장 높이 확보 (>= 50px)', navHeightOk, navBox ? `${Math.round(navBox.height)}px` : 'N/A');

        // 2-2) 상단 햄버거 메뉴 토글 및 오버레이 드로어
        const btnMenuMob = mobPage.locator('#btn-menu');
        const isMenuVisible = await btnMenuMob.isVisible();
        record('모바일 상단 햄버거 버튼(☰) 노출', isMenuVisible);

        if (isMenuVisible) {
            await btnMenuMob.click();
            await mobPage.waitForTimeout(300);
            const isDrawerOpen = await mobPage.evaluate(() => document.body.classList.contains('snw-sidebar-open'));
            record('햄버거 터치 시 사이드바 드로어 오픈 (body.snw-sidebar-open)', isDrawerOpen);

            await btnMenuMob.click();
            await mobPage.waitForTimeout(300);
            const isDrawerClosed = await mobPage.evaluate(() => !document.body.classList.contains('snw-sidebar-open'));
            record('햄버거 재터치 시 사이드바 드로어 정상 닫힘', isDrawerClosed);
        }

        // 2-3) 모바일 대시보드 3탭 전환 터치 인터랙션
        await mobPage.click('[data-dash-tab="env"]');
        await mobPage.waitForTimeout(300);
        const isMobEnvVisible = await mobPage.locator('[data-dash-content="env"]').isVisible();
        record('모바일 [환경] 탭 터치 전환', isMobEnvVisible);

        await mobPage.click('[data-dash-tab="preset"]');
        await mobPage.waitForTimeout(300);
        const isMobPresetVisible = await mobPage.locator('[data-dash-content="preset"]').isVisible();
        record('모바일 [프리셋] 탭 터치 전환', isMobPresetVisible);

        // 2-4) 하단 탭 바 원터치 페이지 라우팅 검증 (Fresh Start 5개 탭)
        await mobPage.click('#mobile-bottom-nav a[href="#/wind"]');
        await mobPage.waitForTimeout(300);
        const isWindRouted = mobPage.url().includes('#/wind');
        record('하단 탭 [🌬️ 바람] 원터치 이동', isWindRouted);

        await mobPage.click('#mobile-bottom-nav a[href="#/automation"]');
        await mobPage.waitForTimeout(300);
        const isAutoRouted = mobPage.url().includes('#/automation');
        record('하단 탭 [⚙️ 자동화] 원터치 이동', isAutoRouted);

        await mobPage.click('#mobile-bottom-nav a[href="#/monitor"]');
        await mobPage.waitForTimeout(300);
        const isMonitorRouted = mobPage.url().includes('#/monitor');
        record('하단 탭 [📊 모니터] 원터치 이동', isMonitorRouted);

        await mobPage.click('#mobile-bottom-nav a[href="#/settings"]');
        await mobPage.waitForTimeout(300);
        const isSettingsRouted = mobPage.url().includes('#/settings');
        record('하단 탭 [🔧 설정] 원터치 이동', isSettingsRouted);

        await mobPage.click('#mobile-bottom-nav a[href="#/home"]');
        await mobPage.waitForTimeout(300);
        const isHomeRouted = mobPage.url().includes('#/home');
        record('하단 탭 [🏠 홈] 원터치 복귀', isHomeRouted);

        record('안드로이드 모바일 콘솔 에러 0건 (Clean)', mobErrors.length === 0, `${mobErrors.length}건`);
        const mobScreenshotPath = path.join(REPORT_DIR, 'screenshot_mobile.png');
        await mobPage.screenshot({ path: mobScreenshotPath });
        console.log(`  📸 모바일 스크린샷: ${mobScreenshotPath}`);
        }

    } catch (err) {
        console.error('\n[ERROR] 테스트 실행 중 오류 발생:', err);
        failedChecks++;
    } finally {
        await browser.close();
        srv.close();
    }
    if (RUN) {
        const latest = RUN.finalize();
        console.log(`\n📁 산출물: ${path.relative(REPO_ROOT, RUN.path)} → ${path.relative(REPO_ROOT, latest)}`);
    }

    console.log('\n================================================================');
    console.log(` 🏁 정밀 점검 결과: 총 ${totalChecks}건 중 ${passedChecks}건 통과, ${failedChecks}건 실패`);
    console.log('================================================================');

    if (failedChecks > 0) {
        console.error('❌ 일부 UI 점검 항목이 실패하였습니다.');
        process.exit(1);
    } else {
        console.log('🎉 모든 PC 및 안드로이드 브라우저 UI 점검 항목을 100% 통과하였습니다!');
        process.exit(0);
    }
}

// 4. --online: Mock API FSM·설정·fault·reset 시나리오 (0204_017 DS-08 §2.8.2)
async function runOnlineScenarios(browser, srv, ENTRY_URL, record) {
    const api = async (method, p, body) => {
        const r = await fetch(`${srv.baseUrl}${p}`, {
            method, headers: body ? { 'Content-Type': 'application/json' } : {},
            body: body ? JSON.stringify(body) : undefined
        });
        let data = null;
        try { data = await r.json(); } catch (_) { /* no body */ }
        return { status: r.status, data };
    };
    const mockSession = async () => (await api('GET', '/api/v001/session/current')).data || {};
    const waitFor = async (fn, timeoutMs = 4000, stepMs = 100) => {
        const end = Date.now() + timeoutMs;
        let last;
        while (Date.now() < end) {
            last = await fn();
            if (last) return last;
            await new Promise((r) => setTimeout(r, stepMs));
        }
        return last;
    };

    console.log('\n🔌  [O] 온라인 시나리오 (Mock API FSM · 설정 저장 · fault · reset)');
    console.log('----------------------------------------------------------------');
    await api('POST', '/api/mock/reset');
    const initialSession = await mockSession();

    const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
    const page = await ctx.newPage();
    await page.addInitScript(() => {
        localStorage.setItem('snw.onboarded', '1');
        localStorage.setItem('snw.level', 'L2');
    });
    const consoleErrors = [];
    const injected = [];   // 의도적으로 주입한 HTTP 오류 (콘솔 에러 허용 목록)
    page.on('console', (m) => { if (m.type() === 'error') consoleErrors.push(m.text()); });
    page.on('pageerror', (e) => consoleErrors.push(e.message));
    const stateResponses = [];
    const timeline = [];   // 진단: /state 응답·WS 프레임 도착 순서와 세션 상태 (실패 시 출력)
    const t0 = Date.now();
    const sessTag = (doc) => { const s = doc && doc.control && doc.control.session; return s ? `${s.typeName}/${s.state}` : '-'; };
    page.on('request', (r) => {
        const u = new URL(r.url());
        if (u.pathname.startsWith('/api/v001/') && r.method() !== 'GET') timeline.push(`${Date.now() - t0}ms REQ ${r.method()} ${u.pathname}`);
        if (u.pathname === '/api/v001/state') timeline.push(`${Date.now() - t0}ms REQ GET /state`);
    });
    page.on('response', async (r) => {
        if (new URL(r.url()).pathname !== '/api/v001/state') return;
        stateResponses.push(r.status());
        let tag = '?';
        try { tag = sessTag(await r.json()); } catch (_) { /* fault 응답 등 */ }
        timeline.push(`${Date.now() - t0}ms RES GET /state ${r.status()} ${tag}`);
    });
    let wsStateFrames = 0;
    page.on('websocket', (ws) => {
        if (!ws.url().endsWith('/ws/state')) return;
        ws.on('framereceived', (f) => {
            wsStateFrames++;
            let tag = '?';
            try { tag = sessTag(JSON.parse(f.payload)); } catch (_) { /* binary */ }
            timeline.push(`${Date.now() - t0}ms WS  /ws/state ${tag}`);
        });
        ws.on('close', () => timeline.push(`${Date.now() - t0}ms WS  /ws/state CLOSE`));
    });
    const storeSession = async () => page.evaluate(() => {
        const s = (window.SNW && SNW.Store && SNW.Store.get && SNW.Store.get().session) || null;
        return s ? `${s.typeName}/${s.state}/active=${s.active}` : 'null';
    });
    const diag = async (label) => {
        console.log(`  🔎 [진단] ${label}: store=${await storeSession()}, mock=${JSON.stringify(await mockSession()).slice(0, 120)}`);
        timeline.slice(-14).forEach((l) => console.log(`      ${l}`));
    };

    // O-1) 초기 로드: REST state + /ws/state 수신, 오프라인 어댑터 비활성
    await page.goto(ENTRY_URL, { waitUntil: 'networkidle' });
    await page.waitForTimeout(600);
    const online = await page.evaluate(() => window.SNW_OFFLINE === false && !(window.SNW && SNW.Offline && SNW.Offline.active));
    record('[online] O-1 초기 로드: GET /state 200 · /ws/state 수신 · 오프라인 어댑터 비활성',
        online && stateResponses.includes(200) && wsStateFrames >= 1,
        `state=${stateResponses.join('/')}, ws프레임=${wsStateFrames}`);

    // O-2) 세션 FSM: start(FIXED) → pause → resume → stop (UI 버튼 조작)
    const btnPause = page.locator('.snw-card--nowplaying [data-action="pause"]');
    const btnStop = page.locator('.snw-card--nowplaying [data-action="stop"]');
    await page.evaluate(() => SNW.Api.startFixed(40));
    const s1 = await waitFor(async () => { const s = await mockSession(); return s.state === 'ACTIVE' && s.typeName === 'FIXED' ? s : null; });
    const uiActive = await waitFor(async () => (await btnPause.isVisible()) && (await btnPause.textContent()).includes('⏸'));
    await btnPause.click();
    const s2 = await waitFor(async () => (await mockSession()).state === 'PAUSED');
    const uiPaused = await waitFor(async () => (await btnPause.textContent()).includes('▶'));
    await btnPause.click();
    const s3 = await waitFor(async () => (await mockSession()).state === 'ACTIVE');
    await btnStop.click();
    const s4 = await waitFor(async () => { const s = await mockSession(); return s.state === 'COMPLETED' && s.active === false; });
    const uiOff = await waitFor(async () => !(await btnPause.isVisible()));
    if (!(s1 && uiActive && s2 && uiPaused && s3 && s4 && uiOff)) await diag('O-2');
    record('[online] O-2 세션 FSM UI 조작 ACTIVE → PAUSED → ACTIVE → COMPLETED',
        !!(s1 && uiActive && s2 && uiPaused && s3 && s4 && uiOff),
        `start=${!!s1}/${!!uiActive} pause=${!!s2}/${!!uiPaused} resume=${!!s3} stop=${!!s4}/${!!uiOff}`);
    const bad = await api('POST', '/api/v001/session/resume');
    record('[online] O-2b 비허용 전이 거부 (COMPLETED에서 resume → 400 ok:false, 펌웨어 규약)',
        bad.status === 400 && bad.data && bad.data.ok === false, `${bad.status} ${JSON.stringify(bad.data)}`);

    // O-2c) 경합 회귀 (STATE §6.4.4): 조작 이전에 보낸 GET /state 의 오래된 응답이 이후 WS 푸시를 덮어쓰지 않는지
    //       getState 를 '_fetch GET dedupe 를 흉내 내며, 첫 요청은 오래된 ACTIVE 를 600ms 뒤 반환'으로 바꾼다.
    //       refreshNow(A) → 실제 stop(WS COMPLETED 푸시) → 조작 후 refreshNow(B, 진행 중 요청과 겹침)
    await api('POST', '/api/v001/session/start', { type: 'FIXED', payload: { percent: 35 } });
    await waitFor(async () => (await storeSession()).startsWith('FIXED/ACTIVE'));
    await page.evaluate(() => {
        const stale = JSON.parse(JSON.stringify({ control: SNW.Store.get().control }));
        const orig = SNW.Api.getState;
        let pending = null, first = true;
        window.__snwOrigGetState = orig;
        SNW.Api.getState = () => {
            if (pending) return pending;                       // _fetch 의 in-flight GET dedupe 와 동일
            pending = first ? new Promise((r) => setTimeout(() => r(stale), 600)) : orig.call(SNW.Api);
            first = false;
            pending.finally(() => { pending = null; });
            return pending;
        };
        window.__snwRefreshA = SNW.StoreBridge.refreshNow();
    });
    await new Promise((r) => setTimeout(r, 100));
    await api('POST', '/api/v001/session/stop');
    await waitFor(async () => (await storeSession()).startsWith('NONE/COMPLETED'), 2000, 20);   // WS 반영
    await page.evaluate(async () => {
        const b = SNW.StoreBridge.refreshNow();                // 조작 후 새로고침 (A 진행 중)
        await Promise.all([window.__snwRefreshA, b]);
        SNW.Api.getState = window.__snwOrigGetState;
    });
    await page.waitForTimeout(200);
    const raceSess = await storeSession();
    record('[online] O-2c 경합 회귀: 조작 이전 GET /state(dedupe 재사용 포함)가 WS COMPLETED 를 덮어쓰지 않음',
        raceSess.startsWith('NONE/COMPLETED') || raceSess.includes('active=false'), `store=${raceSess}`);

    // O-3) 설정 저장 후 새로고침 유지
    await page.click('#snw-sidebar a[href="#/settings"]');
    const maxInput = page.locator('#log-maxEntries');
    await maxInput.waitFor({ state: 'visible', timeout: 4000 });
    const reloadChk = page.locator('#save-and-reload');
    if (await reloadChk.count()) await reloadChk.setChecked(false);
    await maxInput.fill('77');
    await page.locator('[data-action="save"]').first().click();
    const saved = await waitFor(async () => {
        const sys = (await api('GET', '/api/v001/system')).data || {};
        const dirty = (await api('GET', '/api/v001/config/dirty')).data || {};
        return ((sys.system || {}).logging || {}).maxEntries === 77 && dirty.system === false;
    });
    await page.goto(`${ENTRY_URL}#/settings`, { waitUntil: 'networkidle' });
    await page.locator('#log-maxEntries').waitFor({ state: 'visible', timeout: 4000 });
    const kept = await page.locator('#log-maxEntries').inputValue();
    record('[online] O-3 설정 저장(POST /system → /config/save) 후 새로고침 유지', !!saved && kept === '77', `mock=${!!saved}, 재로드 값=${kept}`);

    // O-4) fault 주입: 409 / 503 → 오류 토스트, 미크래시, 후속 조작 정상
    await page.click('#snw-sidebar a[href="#/home"]');
    await page.waitForTimeout(300);
    await page.evaluate(() => SNW.Api.startFixed(30));
    await waitFor(async () => (await btnPause.isVisible()) && (await btnPause.textContent()).includes('⏸'));
    let toastOk = true;
    for (const status of [409, 503]) {
        await api('POST', '/api/mock/fault', { path: '/api/v001/session/pause', method: 'POST', status, count: 1 });
        injected.push(status);
        await page.evaluate(() => document.querySelectorAll('.snw-toast').forEach((t) => t.remove()));
        await btnPause.click();
        const toast = await waitFor(async () => (await page.locator('.snw-toast--error').count()) > 0, 3000);
        const still = (await mockSession()).state === 'ACTIVE';
        toastOk = toastOk && !!toast && still;
    }
    await btnPause.click();
    const recovered = await waitFor(async () => (await mockSession()).state === 'PAUSED');
    const pageAlive = await page.evaluate(() => !!(window.SNW && SNW.Store && SNW.Store.get));
    record('[online] O-4 fault 409/503 주입 → 오류 토스트 · 상태 불변 · 후속 조작 정상', toastOk && !!recovered && pageAlive,
        `toast=${toastOk}, 후속 pause=${!!recovered}`);

    // O-5) reset → 초기 상태 복원 + WS 브로드캐스트로 UI 반영
    const framesBefore = wsStateFrames;
    const rs = await api('POST', '/api/mock/reset');
    const afterSession = await mockSession();
    const sys = (await api('GET', '/api/v001/system')).data || {};
    const restored = JSON.stringify(afterSession) === JSON.stringify(initialSession)
        && ((sys.system || {}).logging || {}).maxEntries !== 77;
    const wsPushed = await waitFor(async () => wsStateFrames > framesBefore, 3000);
    const uiRestored = await waitFor(async () => (await btnPause.isVisible()) && (await btnPause.textContent()).includes('⏸'));
    if (!uiRestored) await diag('O-5');
    record('[online] O-5 POST /api/mock/reset → 초기 상태 복원 · /ws/state 브로드캐스트 · UI 반영',
        rs.status === 200 && restored && !!wsPushed && !!uiRestored, `복원=${restored}, ws=${!!wsPushed}, ui=${!!uiRestored}`);

    // O-6) 미구현 라우트: 허용 목록 외 0건
    const unmocked = (await api('GET', '/api/mock/unmocked')).data || {};
    const extra = Object.keys(unmocked).filter((k) => !ONLINE_UNMOCKED_ALLOW.includes(k));
    record('[online] O-6 미구현 Mock 라우트 허용 목록 외 0건', extra.length === 0,
        extra.length ? extra.join(', ') : `허용 내 ${Object.keys(unmocked).length}종`);

    // 콘솔 에러: 주입한 상태 코드의 리소스 로드 실패만 허용
    const allowRe = injected.length ? new RegExp(`status of (${injected.join('|')})`) : null;
    const realErrors = consoleErrors.filter((t) => !(allowRe && allowRe.test(t)));
    record('[online] 콘솔 에러 0건 (주입 오류 제외)', realErrors.length === 0, realErrors.slice(0, 3).join(' | ') || `0건 (주입 ${consoleErrors.length - realErrors.length}건 제외)`);
    await page.screenshot({ path: path.join(REPORT_DIR, 'screenshot_online.png') });
    await ctx.close();
}

runE2EUIInspection();

