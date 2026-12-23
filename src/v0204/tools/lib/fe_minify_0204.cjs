#!/usr/bin/env node
// =========================================================
// 소스명   : fe_minify_0204.cjs
// 분류     : 빌드
// 모듈명   : FE 번들 청크 Minify (esbuild transform)
// ---------------------------------------------------------
// 기능 요약:
//  - JS/CSS 청크 1개를 esbuild transform으로 Minify해 --out에 기록(pio_gzip_0204.py가 dist .gz용으로 호출)
//  - minifyWhitespace + minifySyntax만 사용, minifyIdentifiers 금지
//    (window.SNW.* 전역 네임스페이스·HTML 인라인 핸들러·청크 간 전역 참조 보호)
//  - treeShaking:false 명시(app_core 최상위 선언을 app_ui/app_pages가 사용), format/target 미지정(구문 하향 변환 금지)
//  - 종료 코드: 0 성공 / 1 변환 오류(stderr에 esbuild 메시지) / 2 사용법 오류 / 3 esbuild 미설치
// 관련 문서:
//  - FLOW §11.1 · BUDGET §8.5.1
// 사용:
//  node src/v0204/tools/lib/fe_minify_0204.cjs --loader js|css --in <path> --out <path>
// =========================================================
'use strict';

const fs = require('fs');
const path = require('path');

function parseArgs(argv) {
    const out = {};
    for (let i = 0; i < argv.length; i++) {
        const k = argv[i];
        if (k === '--loader' || k === '--in' || k === '--out') {
            out[k.slice(2)] = argv[++i];
        } else {
            return null;
        }
    }
    if (!out.loader || !out.in || !out.out) return null;
    if (out.loader !== 'js' && out.loader !== 'css') return null;
    return out;
}

function main() {
    const args = parseArgs(process.argv.slice(2));
    if (!args) {
        process.stderr.write('usage: fe_minify_0204.cjs --loader js|css --in <path> --out <path>\n');
        return 2;
    }

    let esbuild;
    try {
        esbuild = require('esbuild');
    } catch (e) {
        process.stderr.write('[fe_minify] esbuild 모듈 없음 (cd src/v0204/tools && npm ci)\n');
        return 3;
    }

    let code;
    try {
        code = fs.readFileSync(args.in, 'utf8');
    } catch (e) {
        process.stderr.write(`[fe_minify] 입력 읽기 실패: ${args.in}: ${e.message}\n`);
        return 1;
    }

    let result;
    try {
        result = esbuild.transformSync(code, {
            loader: args.loader,
            minifyWhitespace: true,
            minifySyntax: true,
            minifyIdentifiers: false,
            treeShaking: false,
            charset: 'utf8',
            legalComments: 'none',
            sourcefile: path.basename(args.in),
            logLevel: 'silent',
        });
    } catch (e) {
        const msgs = (e && e.errors) ? e.errors : [];
        if (msgs.length) {
            for (const m of msgs.slice(0, 10)) {
                const loc = m.location ? `${m.location.file}:${m.location.line}:${m.location.column}` : '';
                process.stderr.write(`[fe_minify] ${loc} ${m.text}\n`);
            }
        } else {
            process.stderr.write(`[fe_minify] 변환 실패: ${e && e.message ? e.message : e}\n`);
        }
        return 1;
    }

    try {
        fs.writeFileSync(args.out, result.code, 'utf8');
    } catch (e) {
        process.stderr.write(`[fe_minify] 출력 쓰기 실패: ${args.out}: ${e.message}\n`);
        return 1;
    }
    return 0;
}

process.exitCode = main();
