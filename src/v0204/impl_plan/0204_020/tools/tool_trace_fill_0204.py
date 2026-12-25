#!/usr/bin/env python3
"""
소스명   : tool_trace_fill_0204.py
분류     : 계획 도구(0204_020 단위 10, P5)
모듈명   : 카탈로그 `목표 대응` 열 채우기 + 대응 요약
기능 요약:
  - 카탈로그 274행(UF·ER·CF·AP)마다 목표 모델(prd _03 §4)에서 어떻게 되는지를 이 스크립트의 대응표(TRACE)로 정한다
  - 값 형식(카탈로그 §0.2): `유지 — …` · `흡수→<대상>` · `이동→<위치>` · `삭제(<사유>)`, 사용 수준이 바뀌면 끝에 `[고급]`·`[시스템]`
  - --write: 각 행의 `목표 대응` 열(마지막 칸)을 쓴다. 이미 다른 값이 있으면 덮어쓰지 않고 보고(--force면 덮어씀)
  - --summary: 처리 방법 × 분류 표, 사용 수준 이동 수, 삭제 목록, 목표 기능(F/M)별 흡수 원천 수를 Markdown으로 출력(prd §5.1)
사용:
  python src/v0204/impl_plan/0204_020/tools/tool_trace_fill_0204.py             # 미리보기(바뀔 행·대응표에 없는 행)
  python src/v0204/impl_plan/0204_020/tools/tool_trace_fill_0204.py --write     # 카탈로그에 쓰기
  python src/v0204/impl_plan/0204_020/tools/tool_trace_fill_0204.py --summary   # prd §5.1 요약 표
관련 문서: 0204_020_10_prd_03.md §4·§5 · 0204_020_15_inventory_01.md §0.2 · 0204_020_16_consolidation_01.md §2
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
INV = HERE.parent / "0204_020_15_inventory_01.md"
VERBS = ("유지", "흡수→", "이동→", "삭제(")
SYS = "🛠 시스템"

TRACE: dict[str, str] = {
    # ── 화면 기능 UF ── 홈
    "UF-001": "흡수→F-10 홈 큰 버튼 '수면'(즐겨찾기 '수면', §4.2.3 — U9 해소)",
    "UF-002": "흡수→F-15 즐겨찾기 '사무'(홈 칩)",
    "UF-003": "흡수→F-15 즐겨찾기 '독서'(홈 칩, 숲 바람·집중 — U11 해소)",
    "UF-004": "흡수→F-15 즐겨찾기 '휴식'(홈 칩, 항구 바람·휴식 — U11 해소)",
    "UF-005": "흡수→F-15 즐겨찾기 '운동'(홈 칩)",
    "UF-006": "흡수→F-15 즐겨찾기 '유아'(홈 칩 — B12 해소)",
    "UF-007": "흡수→F-15 즐겨찾기 '반려'(홈 칩 — B12 해소)",
    "UF-008": "흡수→F-07 홈 큰 버튼 '자동 운전'(ⓐ자동·ⓑ자동, 'AI' 이름 삭제 T-02)",
    "UF-009": "흡수→F-08 운전 설정 창 ⓑ느낌 '자동'(기준 = ⓐ바람)",
    "UF-010": "흡수→F-04 큰 버튼 ▾ = 운전 설정 창, 정지는 전원·운전 바 ⏹",
    "UF-011": "흡수→F-14 운전 설정 창 ⓔ조건(세트 편집은 예약 탭 > 멈춤·끄기 조건)",
    "UF-012": "흡수→F-02 하단 운전 바 ⏸/▶",
    "UF-013": "흡수→F-01 홈 전원·운전 바 ⏹",
    "UF-014": "흡수→F-13 홈 끄기 예약 칩(30분·1시간·2시간·시각, 1~720분)",
    "UF-015": "흡수→F-03 운전 바 '바꾸기'(운전 설정 창, 바로 반영)",
    "UF-016": "흡수→F-01 홈 세기 + ⓐ'일정한 바람'(1~5단 = 20~100%, % 입력, DEC-20)",
    "UF-017": "흡수→F-15 홈 즐겨찾기 칩(프로그램도 즐겨찾기로 재생)",
    "UF-018": "흡수→F-11 홈 하루 요약 카드 '다시 켜기'(정지 래치 없음)",
    "UF-019": "흡수→F-07 홈 상태 줄 추천 문구 \"더워요 · 자동 운전 켜기\"(DEC-21)",
    "UF-020": "흡수→F-09 예약 '더우면 켜기'(조건부 켜기, 홈 상태 줄 켜기/끄기)",
    "UF-021": "흡수→F-17 홈 지금 환경 4칸(상세는 분석 > 실시간)",
    "UF-022": "흡수→F-05 운전 설정 창 ⓑ느낌(운전 재시작 없음, BL-031)",
    "UF-023": "흡수→F-04 바람 탭 > 바람 종류 · 운전 설정 창 ⓐ(목록은 `cfg_wind`)",
    # 바람 만들기
    "UF-024": "흡수→F-16 바람 탭 > 프로그램 편집(이름·반복·끝나면) [고급]",
    "UF-025": "흡수→F-16 프로그램 단계(최대 8: 바람·일정한 바람·자동·쉬기) [고급]",
    "UF-026": "흡수→F-05 느낌 '직접 맞추기'(단계별 `feel.custom`) [고급]",
    "UF-027": "흡수→F-16 프로그램 편집 30초 듣기·가상 파형 [고급]",
    "UF-028": "삭제(프로그램에 규칙 없음 — 조건은 운전마다 ⓔ세트, §4.1.5)",
    "UF-029": "흡수→F-16 프로그램 목록 ▶(저장 뒤 바로 재생) [고급]",
    "UF-030": "흡수→F-20 바람 실험실 가상 파형(실제 체험은 F-06 30초 미리 듣기) [고급]",
    "UF-031": "흡수→F-06 30초 미리 듣기(`POST /run/preview`)",
    "UF-032": f"이동→{SYS} > 하드웨어·진단 '시뮬 값'(`hw.sim`) [시스템]",
    "UF-033": "흡수→F-16 바람 탭 > 프로그램 목록 [고급]",
    "UF-034": "흡수→F-16 프로그램 목록 ▶ [고급]",
    "UF-035": "삭제(프로그램에 규칙 없음 — ⓔ세트, Q-04)",
    "UF-036": "흡수→F-16 프로그램 편집·삭제·새로 만들기 [고급]",
    "UF-037": "흡수→F-20 분석 > 바람 실험실(추가·편집·삭제, 합계 10 — W1 해소) [고급]",
    # 자동화
    "UF-038": "흡수→F-12 예약 탭 > 예약 목록(프로그램 없이도 진입 — U4 해소)",
    "UF-039": "흡수→F-12 예약 '무엇을' = 운전 설정 창(숨은 프로필 없음 — U3 해소)",
    "UF-040": "흡수→F-12 예약 '무엇을' ⓐ프로그램",
    "UF-041": "유지 — 예약 편집 이름·요일·시간(+ 발동 방식 시각/더우면 켜기)",
    "UF-042": "삭제(예약 전용 규칙 없음 — '무엇을'의 ⓔ세트, Q-04)",
    "UF-043": "흡수→F-13 운전 바·운전 상세의 끄기 남은 시간 · 끄기 '없음'",
    "UF-044": "흡수→F-13 홈 끄기 예약 칩 · 운전 설정 창 ⓓ",
    "UF-045": "삭제(브라우저가 정지하던 결함 — 끄기 기한은 엔진이 처리, §4.1.3)",
    "UF-046": "흡수→F-14 예약 탭 > 멈춤·끄기 조건(일상·수면 카드)",
    "UF-047": "흡수→F-14 조건 세트 일상·수면 초기값(템플릿 3종 → 세트 2개, 유아는 수면 세트)",
    "UF-048": "흡수→F-14 조건 세트 편집 '지금 환경에서 멈추는지' 미리 보기",
    "UF-049": "흡수→F-14 조건 세트 '사람이 없으면 멈춤'·유지 시간(일반, DEC-16)",
    "UF-050": "흡수→F-14 조건 세트 '서늘하면'(멈춤/끄기, 기준·여유는 고급)",
    "UF-051": "흡수→F-14 조건 세트 '쾌적하면(불쾌지수)' [고급]",
    "UF-052": "흡수→F-13 운전 설정 ⓓ 'N분 뒤'(1~720, 시계 시간 DEC-07)",
    "UF-053": "흡수→F-13 운전 설정 ⓓ '몇 시에'(자정 넘김)",
    "UF-054": "흡수→F-08 ⓑ느낌 '자동'('알림만'은 홈 추천 문구, DEC-21)",
    "UF-055": "흡수→F-09 예약 '더우면 켜기'",
    "UF-056": "삭제(바꾸면 바로 반영되므로 '즉시 적용' 불필요, Q-10)",
    # AI
    "UF-057": "흡수→F-18 AI 창(별도 AI 화면 삭제, Q-07)",
    "UF-058": "흡수→F-18 AI 창 음성(일일 상한 유지)",
    "UF-059": "흡수→F-18 AI 창 빠른 칩",
    "UF-060": f"이동→{SYS} > 기기 관리 'AI 사용량·비용' [시스템]",
    # 모니터·차트·센서·로그
    "UF-061": "흡수→F-21 분석 > 실시간 [고급]",
    "UF-062": "삭제(UF-064와 같은 화면 중복 — 분석 > 차트 하나, D-14)",
    "UF-063": "흡수→F-21 분석 > 운전 기록(요약은 홈 하루 요약 F-11) [고급]",
    "UF-064": "흡수→F-21 분석 > 차트 [고급]",
    "UF-065": "흡수→F-21 분석 > 차트 예상 파형·CSV [고급]",
    "UF-066": "흡수→F-17 홈 지금 환경 · 분석 > 실시간 센서",
    "UF-067": f"이동→{SYS} > 하드웨어·진단 '사람 감지 시험' [시스템]",
    "UF-068": f"이동→{SYS} > 하드웨어·진단 '시스템 로그' [시스템]",
    # 설정·시스템
    "UF-069": "흡수→F-19 설정 > 사용 수준(일반·고급·시스템 관리자, 기본 일반 — U7 해소)",
    "UF-070": f"이동→{SYS} > 기기 관리 '기기 이름' [시스템]",
    "UF-071": f"이동→{SYS} > 하드웨어·진단 '로그 수준' [시스템]",
    "UF-072": f"이동→{SYS} > 기기 관리 '키'(키 시험 포함) [시스템]",
    "UF-073": f"이동→{SYS} > 기기 관리 정보(시스템 정보 3곳 → 1, D-16) [시스템]",
    "UF-074": "유지 — 설정 > 시작 가이드 다시 보기",
    "UF-075": f"이동→{SYS} > 기기 관리 '공장 초기화' 버튼 신설(D-20) [시스템]",
    "UF-076": f"이동→{SYS} > 하드웨어·진단(핀·팬 곡선·센서·LED) [시스템]",
    "UF-077": f"이동→{SYS} > 하드웨어·진단 '통신'(1곳, D-15) [시스템]",
    "UF-078": "흡수→전역 저장 바(저장 안 한 변경 · 저장 · 되돌리기, DEC-06 B′·§4.5.5)",
    "UF-079": f"이동→{SYS} > 기기 관리 Wi-Fi(상태) [시스템]",
    "UF-080": f"이동→{SYS} > 기기 관리 Wi-Fi(설정) [시스템]",
    "UF-081": f"이동→{SYS} > 기기 관리 Wi-Fi(검색·연결) [시스템]",
    "UF-082": f"이동→{SYS} > 기기 관리 '시간·시간대'(저장값 표시 — U2 해소) [시스템]",
    "UF-083": "삭제(UF-077과 중복 — 통신 설정 1곳, D-15)",
    "UF-084": f"이동→{SYS} > 기기 관리 '펌웨어'(확인) [시스템]",
    "UF-085": f"이동→{SYS} > 기기 관리 '펌웨어'(무선 갱신) [시스템]",
    "UF-086": f"이동→{SYS} > 기기 관리 '파일 올리기' [시스템]",
    "UF-087": f"이동→{SYS} > 하드웨어·진단 '진단' [시스템]",
    "UF-088": f"흡수→{SYS} > 기기 관리 '설정 보기·내보내기·가져오기'(키 가림) [시스템]",
    "UF-089": "흡수→전역 저장 바(`/config/save`, 강제 저장 버튼 없음)",
    # 전역 요소
    "UF-090": "흡수→F-03 하단 운전 바(바람·느낌·세기 / 끄기·단계·이유)",
    "UF-091": "유지 — 운전 바 ⏸ · ⏹(F-02)",
    "UF-092": "흡수→F-13 운전 상세 '끄기' 줄 → 바꾸기",
    "UF-093": "흡수→F-14 운전 상세 '조건' 줄(세트 요약 · 조건 보기)",
    "UF-094": "흡수→F-03 운전 상세 '자동 판단' 줄",
    "UF-095": "흡수→F-03 운전 설정 창 ⓐ를 바람 종류로(같은 창, 바로 반영)",
    "UF-096": "흡수→F-08 운전 설정 창 ⓑ '자동'(프로그램과 함께 써도 단계 진행 — B6 해소)",
    "UF-097": "흡수→F-02 운전 상세 잠깐 멈춤·이어 하기·끄기",
    "UF-098": "흡수→F-03 \"7시 저녁 예약 시작 · 방금 바람 유지\" 안내(§4.1.4)",
    "UF-099": "유지 — 머리줄 ✦ AI → AI 창(F-18)",
    "UF-100": "흡수→F-18 AI 창 빠른 칩",
    "UF-101": "유지 — 음성 호출어(설정 > 음성 호출어)",
    "UF-102": "유지 — 머리줄(기기 이름·연결·시각), 언어는 설정 탭",
    "UF-103": "흡수→하단 탭·PC 왼쪽 메뉴(사용 수준별 4/5/6, Q-02 B)",
    "UF-104": "흡수→하단 탭(사용 수준별 4/5/6, Q-02 B)",
    "UF-105": "유지 — 온보딩(첫 바람 = 자연풍 마지막 값, 사용 수준 선택 추가)",
    "UF-106": "유지 — 오프라인 시연 모드(목업만 새 구조로)",
    # ── 엔진 규칙 ER ──
    "ER-01": "흡수→§4.1.2 운전 상태 하나(off·on·paused + hold·watch·last)",
    "ER-02": "흡수→§4.1.3 판정 5줄(안전 > 직접 조작 > 멈춤 > 끄기 > 예약)",
    "ER-03": "흡수→§4.1.2 `last.reason` · 상태 줄 문구(§4.5.4)",
    "ER-04": "흡수→§4.1.2 `run.start`(now·schedule) · `schId`",
    "ER-05": "삭제(정지 래치 없앰 — 끝난 운전은 off + `last.reason`, B4)",
    "ER-06": "삭제(켜진 예약끼리는 겹칠 수 없음, DEC-15 B·26 A)",
    "ER-07": "흡수→§4.1.1 운전 설정 ⓐ바람·ⓑ느낌 조합",
    "ER-08": "흡수→§4.1.1 시작 방식 2개(now · schedule[시각·조건부 켜기])",
    "ER-09": "삭제(이중 상태 없앰 — 상태 하나, B9·B15)",
    "ER-10": "흡수→§4.1.1 `POST /run` 하나(시작 경로 1)",
    "ER-11": "유지 — 이어 하기 유예 60분(§4.1.3)",
    "ER-12": "흡수→§4.1.4 직접 조작 뒤 복귀 규칙(구간 쉼)",
    "ER-13": "흡수→§4.1.2 `/run/stop`(프로필 모드 플래그 없앰 — B3)",
    "ER-14": "유지 — 멈춤 사유 비트(PRESENCE·TEMP·DI + USER, §4.1.2)",
    "ER-15": "흡수→§4.1.2 `last.reason`(래치 없음)",
    "ER-16": "유지 — 조건 세트 평가 순서·히스테리시스(타이머·시각은 ⓓ로, §4.1.5)",
    "ER-17": "흡수→§4.1.1 ⓓ 'N분 뒤'(시계 시간 DEC-07, 1~720)",
    "ER-18": "흡수→§4.1.1 ⓓ '몇 시에'",
    "ER-19": "흡수→§4.1.5 조건 세트 '서늘하면'",
    "ER-20": "흡수→§4.1.5 조건 세트 '쾌적하면(불쾌지수)'",
    "ER-21": "흡수→§4.1.5 조건 세트 '사람이 없으면 멈춤'(유지 600/1800초)",
    "ER-22": "흡수→§4.1.6 ⓑ느낌 '자동'('알림만'은 홈 추천 문구)",
    "ER-23": "삭제(규칙이 붙는 곳 3군데 → 운전마다 ⓔ세트 하나, Q-04)",
    "ER-24": "흡수→§4.1.7 1층 바람 원천(preset·steady·program·auto)",
    "ER-25": "유지 — 바람 종류 물리값 14종(`cfg_wind`, 바람 실험실)",
    "ER-26": "유지 — 느낌 배율(`feels[]`, 2층 곱셈)",
    "ER-27": "삭제(값 치환 없앰 — 2층은 곱셈 하나, §4.1.7)",
    "ER-28": "흡수→§4.1.7 바람을 바꿀 때 2초 섞기(위상 유지 — B10 해소)",
    "ER-29": "유지 — 자연풍 생성",
    "ER-30": "유지 — 풍속 → 출력",
    "ER-31": "흡수→§4.1.7 기기 한계 한 곳(`hw.fanConfig`) · 바람의 세기 범위(D-19)",
    "ER-32": "흡수→§4.1.7 출력 램프 신설(초당 15%p, 정지는 즉시 0)",
    "ER-33": "흡수→§4.1.7 일정한 바람도 곡선을 거침(B14 해소)",
    "ER-34": "유지 — 프로그램 시퀀서(단위 20 수정분 + `end`·단계 자동)",
    "ER-35": "흡수→§4.1.6 쾌적 판단 1개(여유 1.0·최소 유지 10분·5분 평균 — B10)",
    "ER-36": "흡수→§4.1.3 예약 '조건부 켜기'(구간 안에서만 — B5 해소)",
    "ER-37": "흡수→§4.1.6 ⓐ바람 '자동'(10분 유지)",
    "ER-38": "흡수→§4.1.6 ⓑ느낌 '자동'",
    "ER-39": "흡수→§4.1.1 ⓓ 끄기 하나(세션 타이머 없앰 — B7·B8)",
    "ER-40": "삭제(옛 override 경로·20분 만료 없앰, B17)",
    "ER-41": "삭제(`/simulation` 직접 변경 없앰 — 바람 실험실 편집 + 미리 듣기, B11)",
    "ER-42": "흡수→§4.1.4 `/run/follow-schedule` · 구간 쉼(수동 우선 플래그 없앰 — B16)",
    "ER-43": "흡수→§4.1.8 부팅 복원(NVS `run` 한 덩어리, DEC-02 A — B13)",
    # ── 설정·데이터 CF ──
    "CF-001": "유지 — 설정 경로표(파일 9종으로 갱신)",
    "CF-002": "삭제(`cfg_motion` 파일 없앰, §4.2.1)",
    "CF-003": "흡수→`cfg_auto.conditions` 세트 유지 시간(D-18)",
    "CF-004": "삭제(실행 상태라 설정 아님 — 바람 값은 `cfg_wind`, §4.2.1)",
    "CF-005": "이동→`cfg_system.hw.sim`(시뮬 주기) [시스템]",
    "CF-006": "유지 — NVS 사양 메타",
    "CF-007": "유지 — NVS 사양(목표 약 7키로 갱신, §4.2.5)",
    "CF-008": "유지 — 정적 자산 목록",
    "CF-009": "유지 — 페이지 정의(화면 6개로 갱신, §4.5.1)",
    "CF-010": "유지 — 페이지 자산",
    "CF-011": "유지 — 정적 경로 재지정",
    "CF-012": "유지 — 예약 파일 메타(`version` 2)",
    "CF-013": "흡수→`cfg_schedules.schedules[]` v2(`trigger`·`spec`, 켜기/끄기는 NVS `sch_en`)",
    "CF-014": "흡수→`schedules[]`의 `days`·`start`·`end`(한 단계로)",
    "CF-015": "삭제(예약 전용 규칙 없음 — `spec.cond` 세트, Q-04)",
    "CF-016": "유지 — 기기 출력 한계 한 곳(D-19)",
    "CF-017": "유지 — PWM",
    "CF-018": "유지 — 상태 LED(+ 상태 표시 §4.1.9)",
    "CF-019": "유지 — PIR 핀·떨림 제거(`holdSec` 삭제, D-18)",
    "CF-020": "유지 — 온습도 센서",
    "CF-021": "유지 — 기기 이름·버전(+ `meta.hostname`, DEC-19)",
    "CF-022": "유지 — 기기 API 키·AI 키(값 비밀)",
    "CF-023": "유지 — 로그 수준",
    "CF-024": "유지 — WS 채널(3채널 state·chart·log로 갱신)",
    "CF-025": "유지 — 시간 동기화(편집은 🛠 시스템 > 기기 관리)",
    "CF-026": "흡수→`cfg_programs` 메타",
    "CF-027": "흡수→`cfg_programs.programs[]`(단계 1개짜리는 `cfg_favorites`, §4.2.2)",
    "CF-028": "유지 — Wi-Fi 모드",
    "CF-029": "유지 — 기기 AP(비밀번호 비밀)",
    "CF-030": "유지 — 공유기 목록(비밀번호는 `.env`)",
    "CF-031": "흡수→`cfg_wind` 메타",
    "CF-032": "흡수→`cfg_wind.winds[]`(이름 정리 DEC-27, 사용자 바람 추가 — 합계 10)",
    "CF-033": "흡수→`cfg_wind.feels[]`",
    "CF-034": "흡수→NVS `run`(실행 상태 한 덩어리, §4.1.8)",
    "CF-035": "삭제(override 없앰 — 실행 상태는 NVS `run`)",
    "CF-036": "삭제(수동 우선 플래그 없앰, §4.1.4)",
    "CF-037": "흡수→조건부 켜기 예약(출하 기본 '더우면 켜기' 꺼짐, DEC-14)",
    "CF-038": "유지 — NVS AI 사용량 4키",
    "CF-039": "유지 — 브라우저 화면 설정(`level` 기본 일반, `lastPreset`은 NVS `recent`)",
    # ── API AP (목표 경로는 /api/v002, §4.3.1) ──
    "AP-001": "유지 — `GET /version`",
    "AP-002": "흡수→`GET /device/firmware`",
    "AP-003": "흡수→`GET·PATCH /device` · `GET·PUT /hw` · `PUT /device/keys`",
    "AP-004": "흡수→`POST /device/reboot`",
    "AP-005": "흡수→`POST /device/factory-reset`",
    "AP-006": "흡수→`GET /diag`(진단 + 지표)",
    "AP-007": "흡수→`GET /diag`",
    "AP-008": "유지 — `GET /logs`",
    "AP-009": "흡수→`GET /device/keys/test`",
    "AP-010": "흡수→`POST /device/time`(시각 모름 안내에서 사용)",
    "AP-011": "유지 — `GET /menu`",
    "AP-012": "흡수→`GET /device/wifi/scan`",
    "AP-013": "흡수→`GET /device/wifi`",
    "AP-014": "흡수→`GET·PUT /device/wifi`",
    "AP-015": "유지 — `GET /state`(+ 쉼·지켜봄·다음 예약)",
    "AP-016": "흡수→`POST /run`(spec 또는 즐겨찾기 id)",
    "AP-017": "흡수→`POST /run/pause`",
    "AP-018": "흡수→`POST /run/resume`",
    "AP-019": "흡수→`POST /run/stop`(`holdMin`)",
    "AP-020": "흡수→`PATCH /run`(ⓓ·ⓔ) · `PUT /conditions`",
    "AP-021": "흡수→`GET /state`",
    "AP-022": "흡수→`POST /run/follow-schedule` · `/run/hold`",
    "AP-023": "삭제(프로필 모드 없앰 — W2·B3)",
    "AP-024": "흡수→`POST /run/stop`",
    "AP-025": "흡수→`POST /run`(ⓐ steady)",
    "AP-026": "흡수→`POST /run`(ⓐ preset)",
    "AP-027": "흡수→`POST /run/stop`",
    "AP-028": "삭제(정지 래치 없앰 — 확인 불필요, B4)",
    "AP-029": "삭제(운전 모드 없앰 — 시작 방식은 `run.start`)",
    "AP-030": "흡수→`PATCH /run`(ⓓ끄기)",
    "AP-031": "흡수→`PATCH /run` · `PUT /winds/{code}` + `/run/preview`(B11)",
    "AP-032": "흡수→`GET /state` · `GET /chart`",
    "AP-033": "흡수→`GET·PUT /conditions`(유지 시간) · `GET·PUT /hw`(시뮬 주기)",
    "AP-034": "흡수→`POST /hw/pir/feed`",
    "AP-035": "흡수→`GET /state`(쾌적 판단)",
    "AP-036": "흡수→`GET·PUT /auto` · 조건부 켜기 예약",
    "AP-037": "유지 — `GET /config`(키 가림, 내보내기)",
    "AP-038": "유지 — `POST /config/save`",
    "AP-039": "유지 — `GET /config/dirty`",
    "AP-040": "흡수→`POST /device/factory-reset`",
    "AP-041": "흡수→`POST /config/revert`(파일에서 다시 읽기)",
    "AP-042": "흡수→`GET /winds`",
    "AP-043": "흡수→`GET·POST /winds`",
    "AP-044": "흡수→`PUT·DELETE /winds/{code}`(W1 해소, 쓰는 곳 있으면 409)",
    "AP-045": "유지 — `GET·POST /schedules`(켜진 예약과 겹치면 409)",
    "AP-046": "유지 — `PUT·DELETE /schedules/{id}`",
    "AP-047": "흡수→`GET·POST /programs` · `GET·POST /favorites`",
    "AP-048": "흡수→`PUT·DELETE /programs/{id}` · `/favorites/{id}`",
    "AP-049": "삭제(일괄 수정 — 화면 미사용)",
    "AP-050": "흡수→`GET /history`",
    "AP-051": "흡수→`GET /history/events`",
    "AP-052": "흡수→`GET /history/export`",
    "AP-053": "흡수→`GET /history`(타임라인)",
    "AP-054": "흡수→`GET /history`(하루 요약)",
    "AP-055": "흡수→`GET /state`",
    "AP-056": "흡수→`GET /chart`",
    "AP-057": "흡수→`POST /ai/chat`",
    "AP-058": "흡수→`POST /ai/action`",
    "AP-059": "유지 — `POST /ai/live/token`",
    "AP-060": "유지 — `POST /ai/live/function`",
    "AP-061": "유지 — `GET /ai/live/config`",
    "AP-062": "흡수→`GET /ai/usage`",
    "AP-063": "흡수→`POST /ai/usage`(음성 사용량 보고 — §4.3.1 보완)",
    "AP-064": "흡수→`DELETE /ai/usage`",
    "AP-065": "흡수→`POST /device/files`",
    "AP-066": "흡수→`POST /device/firmware`",
    "AP-067": "유지 — `/index.html`",
    "AP-068": "유지 — WS `/ws/state`",
    "AP-069": "흡수→WS `/ws/state`",
    "AP-070": "유지 — WS `/ws/chart`",
    "AP-071": "흡수→WS `/ws/state`",
    "AP-072": "유지 — WS `/ws/log`",
    "AP-073": "흡수→AI `start_run`",
    "AP-074": "흡수→AI `start_run`",
    "AP-075": "흡수→AI `start_run`",
    "AP-076": "흡수→AI `pause_run`",
    "AP-077": "흡수→AI `resume_run`",
    "AP-078": "흡수→AI `stop_run`",
    "AP-079": "흡수→AI `change_run`(ⓓ)",
    "AP-080": "유지 — AI `get_status`",
    "AP-081": "흡수→AI `list_favorites`",
    "AP-082": "흡수→AI `save_favorite`",
    "AP-083": "흡수→AI `follow_schedule`",
    "AP-084": "유지 — AI `add_schedule`(+ 발동 방식)",
    "AP-085": "유지 — AI `list_schedules`",
    "AP-086": "흡수→AI `start_run`(자동 운전) · `add_schedule`(더우면 켜기)",
}

ROW = re.compile(r"^\|\s*((?:UF|ER|CF|AP)-\d+)\s*\|")


def verb(v: str) -> str:
    for k in VERBS:
        if v.startswith(k):
            return k.rstrip("→(")
    return "?"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true", help="카탈로그에 쓰기")
    ap.add_argument("--force", action="store_true", help="기존 값과 다른 행도 덮어쓴다")
    ap.add_argument("--summary", action="store_true", help="prd §5.1 요약 표 출력")
    a = ap.parse_args()

    bad = [k for k, v in TRACE.items() if verb(v) == "?"]
    if bad:
        print(f"[TRACE] 형식 오류 {bad}")
        return 1
    inv = INV.read_text(encoding="utf-8")
    lines = inv.split("\n")
    seen, changed, kept, missing = set(), 0, [], []
    for i, ln in enumerate(lines):
        m = ROW.match(ln)
        if not m:
            continue
        rid = m.group(1)
        seen.add(rid)
        cells = ln.split("|")
        cur = cells[-2].strip()
        new = TRACE.get(rid)
        if new is None:
            missing.append(rid)
            continue
        if cur == new:
            continue
        if cur and not a.force:
            kept.append(rid)
            continue
        cells[-2] = f" {new} "
        lines[i] = "|".join(cells)
        changed += 1
    extra = sorted(set(TRACE) - seen)
    print(f"[TRACE] 카탈로그 행 {len(seen)} · 대응표 {len(TRACE)} · 바뀔 행 {changed} · 다른 값 유지 {len(kept)} · "
          f"대응표에 없는 행 {len(missing)} · 카탈로그에 없는 대응표 ID {len(extra)}")
    for rid in missing + extra:
        print(f"[TRACE]   확인 필요: {rid}")

    if a.summary:
        kinds = ["UF", "ER", "CF", "AP"]
        cnt = defaultdict(Counter)
        lv = Counter()
        for k, v in TRACE.items():
            cnt[k[:2]][verb(v)] += 1
            for t in ("[고급]", "[시스템]"):
                if t in v:
                    lv[(k[:2], t)] += 1
        order = ["유지", "흡수", "이동", "삭제"]
        print("\n| 처리 | " + " | ".join(kinds) + " | 합계 |")
        print("|---|" + "---:|" * (len(kinds) + 1))
        for o in order:
            row = [cnt[k][o] for k in kinds]
            print(f"| {o} | " + " | ".join(map(str, row)) + f" | {sum(row)} |")
        tot = [sum(cnt[k].values()) for k in kinds]
        print("| **합계** | " + " | ".join(map(str, tot)) + f" | **{sum(tot)}** |")
        print("\n사용 수준 이동: " + ", ".join(f"{k} {t} {n}" for (k, t), n in sorted(lv.items())))
        fsrc = Counter()
        for k, v in TRACE.items():
            for f in re.findall(r"\b([FM]-\d{2})\b", v):
                fsrc[f] += 1
        print("\n목표 기능별 흡수 원천 수: " + " · ".join(f"{f} {n}" for f, n in sorted(fsrc.items())))
        print("\n삭제 목록:")
        for k, v in TRACE.items():
            if verb(v) == "삭제":
                print(f"- {k}: {v}")

    if a.write and changed and not missing:
        INV.write_text("\n".join(lines), encoding="utf-8", newline="\n")
        print(f"[TRACE] 카탈로그에 {changed}행을 썼다")
    elif a.write and missing:
        print("[TRACE] 대응표에 없는 행이 있어 쓰지 않았다")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
