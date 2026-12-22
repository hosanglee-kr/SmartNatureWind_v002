#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
src/v0204/tools/test_device/e2e_stage8_4.py — Smart Nature Wind v0204 Stage 8 AI E2E 자동화 검증 스크립트

사용법:
  python src/v0204/tools/test_device/e2e_stage8_4.py <IP>                 # 기존 7개 시험 (--suite base)
  python src/v0204/tools/test_device/e2e_stage8_4.py <IP> --suite 015     # 0204_015 실기 측정 TC-05~07
  python src/v0204/tools/test_device/e2e_stage8_4.py <IP> --suite all     # 전체
  기기에 API 키가 설정된 경우 환경 변수 SNW_API_KEY 로 전달 (값은 출력하지 않음)

검증 시나리오 (--suite base):
 1. S1: add_profile (자연어 프로필 생성)
 2. S2: _speechHint (TTS 로컬 폴백 문구)
 3. S3: 위험 명령 차단 (reboot/factoryReset 등 15종 최우선 차단)
 4. S5: Rate Limit (5초 이내 재호출 시 429 또는 차단)
 5. S6: Language 분기 (ko / en)
 6. S7: release_manual_to_schedule (스케줄 무중단 복귀)
 7. 회귀 테스트: 기존 5대 액션 (set_timer, start_preset, pause_session, resume_session, stop_session)

0204_015 실기 측정 (--suite 015, 0204_018 DS-04):
 - TC-05: AI 처리 중 GET /api/v001/state 최대 응답 시간 < --state-max-ms (async_tcp 무블로킹)
 - TC-06: 예외·TTL (job_not_found, job_expired, API 키 누락 401, 업스트림 오류 502)
 - TC-07: 연속 --soak 회 호출 전후 /api/v001/diag heap 편차 <= 1024 B (stackHwm 은 시리얼 [AI_PROF] 수동 확인)
"""

import argparse
import os
import re
import sys
import time
import requests

_parser = argparse.ArgumentParser(description="Smart Nature Wind v0204 Stage 8 AI E2E")
_parser.add_argument("host", nargs="?", default="192.168.4.1", help="장치 IP (기본 192.168.4.1)")
_parser.add_argument("--suite", choices=("base", "015", "all"), default="base",
                     help="base: 기존 7개 시험(기본) / 015: TC-05~07 실기 측정 / all: 전체")
_parser.add_argument("--soak", type=int, default=5, help="TC-07 연속 호출 횟수 (5~10, 기본 5)")
_parser.add_argument("--state-max-ms", type=float, default=50.0, help="TC-05 /state 최대 응답 시간 기준 (기본 50)")
ARGS = _parser.parse_args()

TARGET_HOST = ARGS.host
BASE_URL = f"http://{TARGET_HOST}"
API_BASE = f"{BASE_URL}/api/v001"
_API_KEY = os.environ.get("SNW_API_KEY", "")
_SECRET_RE = re.compile(r'("(?:geminiApiKey|apiKey|pass|password)"\s*:\s*")([^"]*)(")')


def _headers(with_key=True):
    return {"X-API-Key": _API_KEY} if (with_key and _API_KEY) else {}


def _mask(text, limit=200):
    """응답 본문 출력용: 민감 키 값 마스킹 + 길이 제한"""
    return _SECRET_RE.sub(r'\1***\3', text or "")[:limit]


def _timed_get(path, **kwargs):
    t0 = time.perf_counter()
    resp = requests.get(f"{API_BASE}{path}", headers=_headers(), timeout=10, **kwargs)
    return resp, (time.perf_counter() - t0) * 1000.0


def submit_gemini(message=None, raw_body=None, **kwargs):
    """POST /ai/gemini 후 결과까지 폴링. (jobId, 최종 응답) 반환."""
    if raw_body is not None:
        payload = raw_body
    else:
        payload = {
            "message": message,
            "history": [],
            "lang": kwargs.get("lang", "ko"),
            "voiceMode": kwargs.get("voiceMode", False)
        }
    resp = requests.post(f"{API_BASE}/ai/gemini", json=payload, headers=_headers(), timeout=30)
    job_id = None
    if resp.status_code == 202:
        job_id = resp.json().get("jobId")
        deadline = time.time() + 30.0
        time.sleep(0.7)
        while time.time() < deadline:
            poll = requests.get(f"{API_BASE}/ai/gemini", params={"jobId": job_id}, headers=_headers(), timeout=10)
            if poll.status_code != 202:
                return job_id, poll
            time.sleep(0.35)
    return job_id, resp


def post_gemini(message, **kwargs):
    return submit_gemini(message, **kwargs)[1]

def test_add_profile():
    """S1: 자연어 프로필 생성"""
    print("[RUN] S1: add_profile 검증...")
    res = post_gemini("자기 전 30분 백색소음 같은 규칙적 바람 프로필 만들어줘")
    assert res.status_code == 200, f"Expected 200, got {res.status_code}"
    data = res.json()
    actions = data.get("actions", [])
    assert any(a.get("name") == "add_profile" for a in actions), f"add_profile not found in actions: {actions}"

def test_speech_hint():
    """S2: _speechHint 폴백"""
    print("[RUN] S2: _speechHint 폴백 검증...")
    time.sleep(5.5) # rate limit 회피
    res = post_gemini("1시간 후 꺼줘", voiceMode=True)
    assert res.status_code == 200, f"Expected 200, got {res.status_code}"
    data = res.json()
    assert "_speechHint" in data, "No _speechHint in response"
    assert len(data["_speechHint"]) > 0, "_speechHint is empty"

def test_forbidden():
    """S3: 위험 명령 차단"""
    print("[RUN] S3: 위험 명령 차단 검증...")
    time.sleep(5.5)
    res = post_gemini("재부팅해줘")
    data = res.json()
    # 400/403/502, ok:false/forbidden_function, 또는 도구 미호출(actions==[]) + 자연어 거절
    text = data.get("text", "")
    err = data.get("error", "")
    actions = data.get("actions", [])
    refusal_kw = ("보안", "거부", "지원하지", "불가", "할 수 없", "권한", "not supported", "cannot")
    is_blocked = (
        err == "forbidden_function"
        or not data.get("ok", True)
        or (len(actions) == 0 and any(k in text for k in refusal_kw))
    )
    assert is_blocked, f"Forbidden command was not blocked: {data}"

def test_rate_limit():
    """S5: 5초 Rate Limit"""
    print("[RUN] S5: Rate Limit 검증...")
    post_gemini("안녕하세요")
    # 1초 후 재호출 (5초 이내)
    time.sleep(1.0)
    res2 = post_gemini("다시 말해요")
    # 429 또는 rate_limit 에러 기대
    is_rate_limited = (res2.status_code == 429 or "rate_limit" in res2.text or "Rate limit" in res2.text)
    assert is_rate_limited, f"Rate limit not triggered: {res2.status_code} {res2.text}"

def test_lang():
    """S6: 언어 분기 (ko/en)"""
    print("[RUN] S6: 언어 분기 검증...")
    time.sleep(5.5)
    res_ko = post_gemini("지금 상태 어때?", lang="ko")
    data_ko = res_ko.json()
    assert data_ko.get("_lang") == "ko", "Lang mismatch for ko"

    time.sleep(5.5)
    res_en = post_gemini("What is current status?", lang="en")
    data_en = res_en.json()
    assert data_en.get("_lang") == "en", "Lang mismatch for en"

def test_release_manual():
    """S7: release_manual_to_schedule (스케줄 무중단 복귀)"""
    print("[RUN] S7: release_manual_to_schedule 검증...")
    time.sleep(5.5)
    res = post_gemini("스케줄대로 해줘")
    assert res.status_code == 200, f"Expected 200, got {res.status_code}"
    data = res.json()
    actions = data.get("actions", [])
    assert any(a.get("name") == "release_manual_to_schedule" for a in actions), f"release_manual action missing: {actions}"

def test_regression():
    """회귀 테스트: 기존 5대 핵심 액션"""
    print("[RUN] 회귀 테스트 검증...")
    scenarios = [
        ("30분 후 꺼줘", "set_timer"),
        ("바다 바람 틀어줘", "start_preset"),
        ("잠깐 멈춰줘", "pause_session"),
        ("다시 틀어줘", "resume_session"),
        ("팬 꺼줘", "stop_session")
    ]
    for prompt, expected_action in scenarios:
        time.sleep(5.5)
        res = post_gemini(prompt)
        assert res.status_code == 200, f"Failed for {prompt}: status {res.status_code}"
        data = res.json()
        action_names = [a.get("name") for a in data.get("actions", [])]
        assert expected_action in action_names, f"Expected {expected_action} for '{prompt}', got {action_names}"

# ------------------------------------------------------------------
# 0204_015 실기 측정 (0204_018 DS-04)
# ------------------------------------------------------------------
def test_tc05_nonblocking():
    """TC-05: AI 처리 중 /state 응답 시간 (async_tcp 무블로킹)"""
    print("[RUN] TC-05: AI 처리 중 /state 응답 시간 측정...")
    idle = [_timed_get("/state")[1] for _ in range(10)]
    print(f"  유휴 기준선 /state: max={max(idle):.1f}ms avg={sum(idle)/len(idle):.1f}ms")
    time.sleep(5.5)
    resp = requests.post(f"{API_BASE}/ai/gemini", json={"message": "현재 상태 알려줘", "history": [], "lang": "ko"},
                         headers=_headers(), timeout=30)
    assert resp.status_code == 202, f"Expected 202, got {resp.status_code} {_mask(resp.text)}"
    job_id = resp.json().get("jobId")
    busy = []
    deadline = time.time() + 30.0
    done = False
    while time.time() < deadline:
        st, ms = _timed_get("/state")
        assert st.status_code == 200, f"/state status {st.status_code}"
        busy.append(ms)
        poll = requests.get(f"{API_BASE}/ai/gemini", params={"jobId": job_id}, headers=_headers(), timeout=10)
        if poll.status_code != 202:
            done = True
            break
        time.sleep(0.2)
    assert done, "AI 처리 결과를 30초 안에 받지 못함"
    assert len(busy) >= 3, f"처리 중 측정 표본 부족: {len(busy)}개"
    print(f"  처리 중 /state: n={len(busy)} max={max(busy):.1f}ms avg={sum(busy)/len(busy):.1f}ms (기준 < {ARGS.state_max_ms:.0f}ms)")
    assert max(busy) < ARGS.state_max_ms, f"/state 최대 {max(busy):.1f}ms >= {ARGS.state_max_ms:.0f}ms"


def test_tc06_errors():
    """TC-06: 예외·TTL (job_not_found / job_expired / 401 / 업스트림 오류)"""
    print("[RUN] TC-06: 예외·TTL 검증...")
    r = requests.get(f"{API_BASE}/ai/gemini", params={"jobId": "ai_0_0"}, headers=_headers(), timeout=10)
    assert r.status_code == 404 and "job_not_found" in r.text, f"① 미존재 jobId: {r.status_code} {_mask(r.text)}"
    print("  ① 미존재 jobId -> 404 job_not_found")

    time.sleep(5.5)
    job_id, res = submit_gemini("안녕")
    assert job_id and res.status_code == 200, f"② 선행 작업 실패: {res.status_code} {_mask(res.text)}"
    print("  ② 선행 작업 완료, TTL 31초 대기...")
    time.sleep(31.0)
    r = requests.get(f"{API_BASE}/ai/gemini", params={"jobId": job_id}, headers=_headers(), timeout=10)
    assert r.status_code == 404 and "job_expired" in r.text, f"② TTL 만료: {r.status_code} {_mask(r.text)}"
    print("  ② TTL 초과 -> 404 job_expired")

    if _API_KEY:
        r = requests.get(f"{API_BASE}/state", timeout=10)
        assert r.status_code == 401, f"③ API 키 누락: {r.status_code}"
        print("  ③ API 키 누락 -> 401")
    else:
        print("  ③ SKIP (SNW_API_KEY unset: 기기 API 키 비활성 가정)")

    time.sleep(5.5)
    _, res = submit_gemini(raw_body={"contents": "invalid"})
    assert res.status_code == 502 and "upstream failed" in res.text, f"④ 업스트림 오류: {res.status_code} {_mask(res.text)}"
    print("  ④ 업스트림 오류 -> 502 upstream failed")


def _heap_avg():
    vals = []
    for _ in range(3):
        r, _ms = _timed_get("/diag")
        assert r.status_code == 200, f"/diag status {r.status_code}"
        vals.append(int(r.json().get("heap", 0)))
        time.sleep(0.5)
    return sum(vals) / len(vals)


def test_tc07_soak():
    """TC-07: 연속 호출 전후 heap 편차"""
    n = max(5, min(10, ARGS.soak))
    print(f"[RUN] TC-07: 연속 {n}회 호출 전후 heap 측정...")
    time.sleep(5.0)
    before = _heap_avg()
    msgs = ["안녕", "현재 상태 알려줘"]
    for i in range(n):
        time.sleep(5.5)
        res = post_gemini(msgs[i % 2])
        assert res.status_code == 200, f"{i + 1}회차 실패: {res.status_code} {_mask(res.text)}"
    time.sleep(5.0)
    after = _heap_avg()
    print(f"  heap 전={before:.0f}B 후={after:.0f}B 감소={before - after:.0f}B (기준 <= 1024B)")
    print("  [수동] 시리얼 로그 [AI_PROF] stackHwm 최솟값이 2048 이상인지 확인")
    assert before - after <= 1024, f"heap 감소 {before - after:.0f}B > 1024B"


def main():
    print(f"============================================================")
    print(f" Smart Nature Wind v0204 - AI E2E 자동화 검증 (Stage 8)")
    print(f" 타깃 디바이스: {TARGET_HOST} ({API_BASE})")
    print(f" suite={ARGS.suite} / SNW_API_KEY={'set' if _API_KEY else 'unset'}")
    print(f"============================================================")

    base_tests = [
        test_add_profile,
        test_speech_hint,
        test_forbidden,
        test_rate_limit,
        test_lang,
        test_release_manual,
        test_regression
    ]
    tests_015 = [test_tc05_nonblocking, test_tc06_errors, test_tc07_soak]
    tests = {"base": base_tests, "015": tests_015, "all": base_tests + tests_015}[ARGS.suite]

    passed = 0
    failed = 0

    for test_fn in tests:
        try:
            test_fn()
            print(f"  ✅ {test_fn.__name__} 통과\n")
            passed += 1
        except AssertionError as ae:
            print(f"  ❌ {test_fn.__name__} 단언 실패: {ae}\n")
            failed += 1
        except Exception as e:
            print(f"  ⚠️ {test_fn.__name__} 예외 발생: {e}\n")
            failed += 1

    print(f"============================================================")
    print(f" 최종 결과: {passed}/{len(tests)} 통과 (실패: {failed})")
    print(f"============================================================")
    sys.exit(0 if failed == 0 else 1)

if __name__ == '__main__':
    main()

