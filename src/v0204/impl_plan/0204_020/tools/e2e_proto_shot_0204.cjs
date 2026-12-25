// =========================================================
// 소스명   : e2e_proto_shot_0204.cjs
// 분류     : 계획 도구(0204_020 단위 10, P4)
// 모듈명   : 목표 화면 HTML 시안 점검·스크린샷(Playwright)
// ---------------------------------------------------------
// 기능 요약:
//  - 0204_020_17_proto_01.html을 file://로 열어 스마트폰 390×844(시안 기기 화면)에서 화면·창을 차례로 연다
//  - 화면별 스크린샷을 tools/out/proto/ 에 PNG로 저장하고 결과 요약 result.json을 쓴다
//  - 판정: 콘솔 오류 0 · 페이지 예외 0 · 외부 요청 0 · 사용 수준별 하단 탭 4/5/6 ·
//          예약 겹침 안내가 뜨고 제안 버튼으로 풀림 · 더우면 켜기가 켠 운전을 끄면 쉼이 걸림
//  - Playwright는 src/v0204/tools/node_modules 것을 쓴다(사전 `cd src/v0204/tools && npm ci`)
// 관련 문서:
//  - 0204_020_10_prd_03.md §4.5 · 0204_020_12_plan_checklist_01.md 게이트 PROTO
// 사용:
//  node src/v0204/impl_plan/0204_020/tools/e2e_proto_shot_0204.cjs [--headed] [--no-shot]
// =========================================================
'use strict';
const fs = require('fs');
const path = require('path');
const { pathToFileURL } = require('url');

const HERE = __dirname;
const ROOT = path.resolve(HERE, '../../../../..');
const PROTO = path.resolve(HERE, '../0204_020_17_proto_01.html');
const OUT = path.join(HERE, 'out', 'proto');
const args = process.argv.slice(2);
const HEADED = args.includes('--headed');
const SHOT = !args.includes('--no-shot');

let playwright;
try { playwright = require(path.join(ROOT, 'src/v0204/tools/node_modules/playwright')); }
catch (e) { console.error('[PROTO] Playwright 없음 — cd src/v0204/tools && npm ci'); process.exit(2); }

// 화면 목록: [파일 이름, 설명, 준비 동작(page 안에서 실행할 함수 본문 — window.proto 사용)]
const SHOTS = [
  ['01_home_off', '홈 — 꺼짐(일반)', "proto.setLevel('basic');proto.setScenario('off');proto.go('home')"],
  ['02_home_natural', '홈 — 자연풍 운전 중', "proto.setScenario('natural')"],
  ['03_home_watch', '홈 — 더우면 켜기 지켜보는 중', "proto.setScenario('watch')"],
  ['04_home_hold', '홈 — 직접 꺼서 쉬는 중', "proto.setScenario('hold')"],
  ['05_home_paused', '홈 — 사람이 없어 멈춤', "proto.setScenario('paused')"],
  ['06_home_notime', '홈 — 시각 모름', "proto.setScenario('notime')"],
  ['07_sheet_spec_run', '운전 설정 창 — 지금 운전 바꾸기', "proto.setScenario('natural');proto.open('spec')"],
  ['08_sheet_detail_sleep', '운전 상세 — 수면 예약(프로그램)', "proto.setScenario('sleep');proto.open('detail')"],
  ['09_snack_stop_cond', '더우면 켜기가 켠 운전을 끔 → 쉼 안내', "proto.setScenario('condon');proto.act('stop')"],
  ['10_sheet_holdlen', '쉬는 시간 바꾸기', "proto.setScenario('hold');proto.open('holdlen')"],
  ['11_runbar_winend', '운전 바 — 예약 끝나면 꺼짐 · 계속 켜 두기', "proto.setScenario('winend')"],
  ['12_snack_replaced', '예약이 운전을 바꿈 · 방금 바람 유지', "proto.setScenario('replaced')"],
  ['13_wind_fav', '바람 탭 — 즐겨찾기', "proto.setScenario('off');proto.go('wind');proto.seg('wind','fav')"],
  ['14_wind_kinds', '바람 탭 — 바람 종류', "proto.seg('wind','kinds')"],
  ['15_sched_list', '예약 탭 — 목록(지켜보는 중)', "proto.setScenario('watch');proto.go('sched');proto.seg('sch','list')"],
  ['16_sched_overlap', '예약 편집 — 겹침 안내', "proto.setScenario('off');proto.demo('overlap')"],
  ['17_sched_cond_edit', '예약 편집 — 더우면 켜기(고급 조건)', "proto.setLevel('adv');proto.setScenario('off');proto.go('sched');proto.act('schedit:1')"],
  ['18_cond_sleep', '조건 세트 — 수면', "proto.setLevel('basic');proto.setScenario('off');proto.go('sched');proto.seg('sch','cond');proto.open('cond:sleep')"],
  ['19_wind_prog_adv', '바람 탭 — 프로그램(고급)', "proto.setLevel('adv');proto.setScenario('off');proto.go('wind');proto.seg('wind','prog')"],
  ['20_prog_edit', '프로그램 편집(고급)', "proto.act('progedit:1')"],
  ['21_ana_hist', '분석 탭 — 운전 기록(고급)', "proto.close();proto.go('ana');proto.seg('ana','hist')"],
  ['22_sys_dev', '시스템 탭 — 기기 관리(시스템 관리자, 탭 6개)', "proto.setLevel('sys');proto.go('sys');proto.seg('sys','dev')"],
  ['23_savebar', '전역 저장 바 — 저장 안 한 변경', "proto.setScenario('dirty');proto.go('home')"],
  ['24_ai', 'AI 창', "proto.setLevel('basic');proto.setScenario('natural');proto.open('ai')"],
  ['25_settings', '설정 탭', "proto.close();proto.go('set')"],
  ['26_light_home', '밝은 테마 — 홈', "proto.act('themeset:light');proto.setScenario('natural');proto.go('home')"],
];

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await playwright.chromium.launch({ headless: !HEADED });
  const ctx = await browser.newContext({ viewport: { width: 760, height: 900 }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  const consoleErr = [], pageErr = [], external = [];
  page.on('console', m => { if (m.type() === 'error') consoleErr.push(m.text()); });
  page.on('pageerror', e => pageErr.push(String(e)));
  page.on('request', r => { const u = r.url(); if (!/^(file:|data:|about:|blob:)/.test(u)) external.push(u); });

  await page.goto(pathToFileURL(PROTO).href);
  await page.waitForFunction(() => !!window.proto);
  const frame = page.locator('#frame');
  const results = [], fails = [];
  const check = (name, ok, detail) => { results.push({ check: name, ok, detail }); if (!ok) fails.push(name + (detail ? ' — ' + detail : '')); };

  // 1) 화면별 스크린샷
  for (const [file, desc, js] of SHOTS) {
    try {
      await page.evaluate(js);
      await page.waitForTimeout(80);
      if (SHOT) await frame.screenshot({ path: path.join(OUT, file + '.png') });
      results.push({ shot: file, desc, ok: true });
    } catch (e) { check('화면 ' + file, false, String(e).slice(0, 160)); }
  }
  await page.evaluate("proto.act('themeset:dark')");

  // 2) 사용 수준별 하단 탭 수 (Q-02 B: 4/5/6)
  for (const [lv, n] of [['basic', 4], ['adv', 5], ['sys', 6]]) {
    const tabs = await page.evaluate(l => { proto.setLevel(l); return proto.state().tabs; }, lv);
    check('하단 탭 ' + lv, tabs.length === n, tabs.join(','));
  }

  // 3) 예약 겹침 안내와 제안으로 풀림 (DEC-020-10-15 B, 켜진 예약끼리)
  await page.evaluate("proto.setLevel('basic');proto.setScenario('off');proto.demo('overlap')");
  check('겹침 안내 표시', await page.locator('#overlap').count() === 1);
  await page.locator('#overlap button.btn.sm').first().click();
  check('제안 버튼으로 겹침 해소', await page.locator('#overlap').count() === 0);

  // 4) 더우면 켜기가 켠 운전을 끄면 바로 꺼지고 쉼이 걸림 (DEC-020-10-12 A′)
  const st = await page.evaluate("proto.setScenario('condon');proto.act('stop');proto.state()");
  const snack = await page.locator('#snack').innerText().catch(() => '');
  check('조건부 운전 끔 → 꺼짐', st.run === 'off', JSON.stringify(st));
  check('끈 뒤 쉼 안내', /다시 지켜봐요/.test(snack) && /바꾸기/.test(snack), snack.replace(/\s+/g, ' ').slice(0, 80));

  // 5) PC 폭 배치(왼쪽 메뉴)
  await page.evaluate("proto.close();proto.setScenario('natural');proto.go('home');proto.act('wide')");
  await page.setViewportSize({ width: 1340, height: 800 });
  if (SHOT) await frame.screenshot({ path: path.join(OUT, '27_wide_home.png') });
  const navDir = await page.evaluate(() => getComputedStyle(document.querySelector('#tabs')).flexDirection);
  check('PC 폭 왼쪽 메뉴', navDir === 'column', navDir);

  check('콘솔 오류 0', consoleErr.length === 0, consoleErr.slice(0, 3).join(' | '));
  check('페이지 예외 0', pageErr.length === 0, pageErr.slice(0, 3).join(' | '));
  check('외부 요청 0', external.length === 0, external.slice(0, 3).join(' | '));

  await browser.close();
  const shots = results.filter(r => r.shot).length;
  const summary = { when: new Date().toISOString(), proto: path.relative(ROOT, PROTO).replace(/\\/g, '/'), shots: shots + (SHOT ? 1 : 0), fails, results };
  fs.writeFileSync(path.join(OUT, 'result.json'), JSON.stringify(summary, null, 2));
  for (const r of results.filter(r => r.check)) console.log((r.ok ? '  ✅ ' : '  ❌ ') + r.check + (r.detail && !r.ok ? ' — ' + r.detail : ''));
  console.log('[PROTO] 스크린샷 ' + summary.shots + '장 → ' + path.relative(ROOT, OUT).replace(/\\/g, '/') + ' · 실패 ' + fails.length);
  process.exit(fails.length ? 1 : 0);
})().catch(e => { console.error('[PROTO] 실행 오류', e); process.exit(2); });
