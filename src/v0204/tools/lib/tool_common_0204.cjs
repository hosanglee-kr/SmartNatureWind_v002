// =========================================================
// 소스명   : tool_common_0204.cjs
// 분류     : 운영
// 모듈명   : 도구 공통 설정·유틸(Node, require 전용)
// ---------------------------------------------------------
// 기능 요약:
//  - findRepoRoot()                : platformio.ini가 있는 저장소 루트
//  - loadToolConfig(overrides)     : tool_config_0204.jsonc + 병합(CLI > ENV(V0204_*) > 파일 > 기본값)
//  - listenFree(server, preferred) : 서버를 직접 listen(preferred>0 → 시도, 실패/0 → OS 할당, 최후 fallback_base+n)
//  - createRunDir(kind, cfg)       : tools/.tmp/run_<ts>_<kind>/ → finalize()로 latest_<kind>/ 미러링
//  - Python 동등 구현: tool_common_0204.py
// 관련 문서:
//  - TEST_PLAN §2.3
// 사용:
//  const tc = require('../lib/tool_common_0204.cjs');
// =========================================================
'use strict';
const fs = require('fs');
const path = require('path');

const CONFIG_NAME = 'tool_config_0204.jsonc';

const DEFAULTS = {
    paths: {
        fe_src_html: 'src/v0204/fe/src/html_v0204',
        fe_src_json: 'src/v0204/fe/src/json',
        fe_dist_html: 'src/v0204/fe/dist/html_v0204',
        fe_dist_json: 'src/v0204/fe/dist/json',
        tmp_root: 'src/v0204/tools/.tmp',
    },
    ports: { e2e_static: 0, mock_api: 0, fallback_base: 8899 },
    timeouts_ms: { nav: 15000, action: 5000, server_ready: 10000 },
    e2e: { headless: true },
    budget: { mode: 'warn', limits_bytes: {} },
    tmp: { keep_runs: 10 },
};

const ENV_MAP = {
    V0204_PORT: ['ports', 'e2e_static', 'int'],
    V0204_MOCK_PORT: ['ports', 'mock_api', 'int'],
    V0204_BUDGET_MODE: ['budget', 'mode', 'str'],
    V0204_TMP_DIR: ['paths', 'tmp_root', 'str'],
    V0204_HEADLESS: ['e2e', 'headless', 'bool'],
};

function findRepoRoot(start = __dirname) {
    let cur = path.resolve(start);
    for (;;) {
        if (fs.existsSync(path.join(cur, 'platformio.ini'))) return cur;
        const up = path.dirname(cur);
        if (up === cur) throw new Error('platformio.ini 를 찾을 수 없음 (저장소 루트 탐색 실패)');
        cur = up;
    }
}

/** 문자열 리터럴 밖의 // · /* *\/ 주석과 후행 쉼표 제거 */
function stripJsonc(text) {
    let out = '';
    let inStr = false;
    for (let i = 0; i < text.length; i++) {
        const c = text[i];
        if (inStr) {
            out += c;
            if (c === '\\' && i + 1 < text.length) { out += text[++i]; continue; }
            if (c === '"') inStr = false;
            continue;
        }
        if (c === '"') { inStr = true; out += c; continue; }
        if (text.startsWith('//', i)) { const j = text.indexOf('\n', i); i = j < 0 ? text.length : j - 1; continue; }
        if (text.startsWith('/*', i)) { const j = text.indexOf('*/', i + 2); i = j < 0 ? text.length : j + 1; continue; }
        out += c;
    }
    return out.replace(/,(\s*[}\]])/g, '$1');
}

function merge(base, over) {
    for (const [k, v] of Object.entries(over || {})) {
        if (v === undefined || v === null) continue;
        if (v && typeof v === 'object' && !Array.isArray(v) && base[k] && typeof base[k] === 'object') merge(base[k], v);
        else base[k] = v;
    }
    return base;
}

function loadToolConfig(overrides = {}, repo = findRepoRoot()) {
    const cfg = JSON.parse(JSON.stringify(DEFAULTS));
    const p = path.join(repo, 'src', 'v0204', 'tools', CONFIG_NAME);
    if (fs.existsSync(p)) merge(cfg, JSON.parse(stripJsonc(fs.readFileSync(p, 'utf8'))));
    else console.warn(`[tool_common_0204] [WARN] ${CONFIG_NAME} 없음 → 기본값 사용`);
    for (const [env, [sec, key, typ]] of Object.entries(ENV_MAP)) {
        const raw = process.env[env];
        if (raw === undefined || raw === '') continue;
        cfg[sec][key] = typ === 'int' ? parseInt(raw, 10)
            : typ === 'bool' ? !['0', 'false', 'no', 'off'].includes(raw.trim().toLowerCase())
            : raw;
    }
    merge(cfg, overrides);
    cfg._repo = repo;
    return cfg;
}

/** http.Server 를 빈 포트로 listen 하고 실제 포트를 반환 (TOCTOU 회피) */
function listenFree(server, preferred = 0, fallbackBase = 8899, host = '127.0.0.1') {
    const tryListen = (port) => new Promise((resolve) => {
        const onErr = () => { server.removeListener('listening', onOk); resolve(null); };
        const onOk = () => { server.removeListener('error', onErr); resolve(server.address().port); };
        server.once('error', onErr);
        server.once('listening', onOk);
        server.listen(port, host);
    });
    return (async () => {
        if (preferred > 0) { const p = await tryListen(preferred); if (p) return p; }
        const p0 = await tryListen(0); if (p0) return p0;
        for (let n = 0; n < 20; n++) { const p = await tryListen(fallbackBase + n); if (p) return p; }
        throw new Error('빈 포트 할당 실패');
    })();
}

function stamp() {
    const d = new Date();
    const z = (n) => String(n).padStart(2, '0');
    return `${d.getFullYear()}${z(d.getMonth() + 1)}${z(d.getDate())}_${z(d.getHours())}${z(d.getMinutes())}${z(d.getSeconds())}`;
}

function createRunDir(kind, cfg = loadToolConfig()) {
    const tmpRoot = path.isAbsolute(cfg.paths.tmp_root) ? cfg.paths.tmp_root : path.join(cfg._repo, cfg.paths.tmp_root);
    fs.mkdirSync(tmpRoot, { recursive: true });
    const base = `run_${stamp()}_${kind}`;
    let dir = path.join(tmpRoot, base);
    for (let n = 2; fs.existsSync(dir); n++) dir = path.join(tmpRoot, `${base}_${n}`);
    fs.mkdirSync(dir, { recursive: true });
    const latest = path.join(tmpRoot, `latest_${kind}`);
    return {
        kind, path: dir, latest,
        finalize() {
            fs.rmSync(latest, { recursive: true, force: true });
            fs.cpSync(dir, latest, { recursive: true });
            const runs = fs.readdirSync(tmpRoot)
                .filter((n) => n.startsWith('run_') && n.includes(`_${kind}`))
                .map((n) => path.join(tmpRoot, n))
                .filter((p) => fs.statSync(p).isDirectory())
                .sort((a, b) => fs.statSync(b).mtimeMs - fs.statSync(a).mtimeMs);
            for (const old of runs.slice(cfg.tmp.keep_runs)) fs.rmSync(old, { recursive: true, force: true });
            return latest;
        },
    };
}

module.exports = { CONFIG_NAME, DEFAULTS, findRepoRoot, stripJsonc, loadToolConfig, listenFree, createRunDir };
