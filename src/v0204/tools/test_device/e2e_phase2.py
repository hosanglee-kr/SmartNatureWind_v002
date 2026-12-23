#!/usr/bin/env python3
"""
소스명   : e2e_phase2.py
분류     : 시험
모듈명   : 실기 회귀 자동화 — PIR·AUTO 위임·규칙 스마트 쾌적
기능 요약:
  - --suite base : T-158(PIR ENV_PAUSED·재개), T-163~T-168(AUTO_FULL·AUTO_SELECT 프리셋/플레이리스트·수동 전환·PIR 유예·세션 규칙 PATCH)
  - --suite 019  : T-169~T-177(규칙 스마트 쾌적 레벨·수동 일시정지·주기 하한·비활성 대상·재시작 유지·AUTO_SELECT 수동 전환) —
    5분 평가 주기를 4회 기다리므로 약 30분
  - 기기 API 키는 환경 변수 SNW_API_KEY로 전달(값은 출력하지 않음)
관련 문서:
  - TEST_PLAN §1.3 · STATE §7.4 · FLOW §7.2
사용:
  python src/v0204/tools/test_device/e2e_phase2.py <DEVICE_IP> [--suite base|019|all] [--period-wait SEC]
"""
import argparse
import os
import sys
import time
import json
import urllib.parse
import urllib.request
import urllib.error

_ap = argparse.ArgumentParser(description='Phase 2 / 0204_019 device regression')
_ap.add_argument('host', nargs='?', default='192.168.4.1')
_ap.add_argument('--suite', choices=['base', '019', 'all'], default='base')
_ap.add_argument('--period-wait', type=int, default=320, help='규칙 평가 1주기 대기(초), 기본 320 = 5분 + 여유')
ARGS = _ap.parse_args()

IP = ARGS.host
BASE = f'http://{IP}/api/v001'
_API_KEY = os.environ.get('SNW_API_KEY', '')
PASS = 0
FAIL = 0


def req(method, path, body=None, form=None):
    url = BASE + path
    data = json.dumps(body).encode('utf-8') if body is not None else None
    headers = {'Content-Type': 'application/json'} if data is not None else {}
    if form is not None:  # 펌웨어가 getParam(..., true)로 본문 파라미터를 읽는 라우트(override/fixed 등)
        data = urllib.parse.urlencode(form).encode('utf-8')
        headers = {'Content-Type': 'application/x-www-form-urlencoded'}
    if _API_KEY:
        headers['X-API-Key'] = _API_KEY
    r = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(r, timeout=5) as resp:
        raw = resp.read().decode('utf-8')
        return resp.status, json.loads(raw) if raw else {}


def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f'[PASS] {name}')
    else:
        FAIL += 1
        print(f'[FAIL] {name} {detail}')


def get_state():
    _, st = req('GET', '/state')
    return st


def test_t158_pir_pause_resume():
    """T-158: ENV_PAUSED 진입/해제 (PIR)
    대상: CL_CT10_ControlManager::checkTriggers, CL_CT10_ControlManager::feedPIR
    """
    req('POST', '/session/start', {
        'type': 'PRESET',
        'payload': {
            'presetCode': 'OCEAN',
            'rule': {'pirPause': {'enabled': True, 'holdSec': 5}}
        }
    })
    time.sleep(6)
    st = get_state()
    ctrl = st.get('control', {})
    # pauseReason 은 control.session 하위로 노출(API §4.2) — 기존 control.pauseReason 참조 정정
    v_pr = ctrl.get('session', {}).get('pauseReason')
    check('T-158a ENV_PAUSED 진입', ctrl.get('stateCode') == 7 and v_pr == 1,
          {'stateCode': ctrl.get('stateCode'), 'pauseReason': v_pr, 'pauseMask': ctrl.get('triggerRt', {}).get('pauseMask')})

    req('POST', '/motion/pir/feed', {'pir': True})
    time.sleep(2)
    st2 = get_state()
    check('T-158b PIR 재실 자동 재개', st2.get('control', {}).get('stateCode') != 7, st2.get('control'))
    req('POST', '/session/stop', {})


def test_trigger_rt_exposed():
    """사전 조건: /state control.triggerRt 노출 (TempLow/DiLow 시험의 관측 필드)
    대상: CL_CT10_ControlManager::checkTriggers
    TempLow/DiLow PAUSE·STOP 판정(T-159~T-162)은 온습도 주입 API가 없어 미구현 — BL-038, 0204_019_33 대조표
    """
    st = get_state()
    ctrl = st.get('control', {})
    has_trigger_rt = 'triggerRt' in ctrl
    check('triggerRt 필드 노출(사전 조건)', has_trigger_rt, list(ctrl.keys()))


def test_t163_auto_full():
    """T-163: AUTO_FULL 세션 시작 및 trigger 강제 매핑
    대상: CL_CT10_ControlManager::startAutoFullManual, CL_CT10_ControlManager::tickAutoComfort
    """
    req('POST', '/session/start', {'type': 'AUTO_FULL', 'payload': {}})
    time.sleep(1)
    sess = get_state().get('control', {}).get('session', {})
    check('T-163 AUTO_FULL type=4, trigger=4', sess.get('type') == 4 and sess.get('trigger') == 4, sess)
    req('POST', '/session/stop', {})


def test_t164_auto_select_preset():
    """T-164: AUTO_SELECT (PRESET base)
    대상: CL_CT10_ControlManager::startAutoSelectManual, CL_CT10_ControlManager::tickAutoComfort
    """
    req('POST', '/session/start', {
        'type': 'AUTO_SELECT',
        'payload': {'baseType': 'PRESET', 'presetCode': 'OCEAN'}
    })
    time.sleep(1)
    ctrl = get_state().get('control', {})
    sess = ctrl.get('session', {})
    ovr = ctrl.get('override', {})
    check('T-164 AUTO_SELECT PRESET', sess.get('type') == 5 and ovr.get('presetCode') == 'OCEAN', ctrl)
    req('POST', '/session/stop', {})


def test_t165_auto_select_playlist():
    """T-165: AUTO_SELECT (PLAYLIST base)
    대상: CL_CT10_ControlManager::startAutoSelectManual, CL_CT10_ControlManager::tickAutoComfort
    """
    req('POST', '/session/start', {
        'type': 'AUTO_SELECT',
        'payload': {'baseType': 'PLAYLIST', 'profileId': 1}
    })
    time.sleep(1)
    sess = get_state().get('control', {}).get('session', {})
    check('T-165 AUTO_SELECT PLAYLIST', sess.get('type') == 5, sess)
    req('POST', '/session/stop', {})


def test_t166_auto_manual_override():
    """T-166: AUTO 중 사용자 수동 개입 -> trigger=MANUAL(1)
    대상: CL_CT10_ControlManager::markUserManualChange
    """
    req('POST', '/session/start', {'type': 'AUTO_FULL', 'payload': {}})
    time.sleep(1)
    req('POST', '/control/override/fixed', form={'percent': 60})  # 본문 파라미터 — 기존 쿼리 문자열 전송은 400
    time.sleep(1)
    sess = get_state().get('control', {}).get('session', {})
    # [0204_019] 계약 [PAUSE-STOP-6]: trigger → MANUAL(1), type 유지(AUTO_FULL=4) — 기존 기대값 type == 3 정정
    check('T-166 AUTO 중 수동 개입', sess.get('trigger') == 1 and sess.get('type') == 4, _brief(sess))
    req('POST', '/session/stop', {})


def test_t167_pir_grace_and_resume_bypass():
    """T-167: PIR 시작 직후 유예 & 수동 재개 1시간 유예
    대상: CL_CT10_ControlManager::checkTriggers, CL_CT10_ControlManager::resumeSession
    """
    req('POST', '/session/start', {
        'type': 'PRESET',
        'payload': {
            'presetCode': 'OCEAN',
            'rule': {'pirPause': {'enabled': True, 'holdSec': 10}}
        }
    })
    time.sleep(2)
    ctrl1 = get_state().get('control', {})
    check('T-167a 시작 직후 유예(stateCode!=7)', ctrl1.get('stateCode') != 7, ctrl1)
    time.sleep(10)
    req('POST', '/session/resume', {})
    time.sleep(1)
    ctrl2 = get_state().get('control', {})
    check('T-167b 수동 재개 유예(stateCode!=7)', ctrl2.get('stateCode') != 7, ctrl2)
    req('POST', '/session/stop', {})


def test_t168_patch_session_rule():
    """T-168: PATCH /api/v001/session/rule 실시간 규칙 갱신
    대상: CL_CT10_ControlManager::updateActiveSessionRule
    """
    req('POST', '/session/start', {
        'type': 'PRESET',
        'payload': {
            'presetCode': 'OCEAN',
            'rule': {'timer': {'enabled': True, 'minutes': 60}}
        }
    })
    time.sleep(1)
    rt1 = get_state().get('control', {}).get('triggerRt', {})
    t_start = rt1.get('timerStartMs')
    code, _ = req('PATCH', '/session/rule', {
        'timer': {'enabled': True, 'minutes': 120}
    })
    time.sleep(1)
    rt2 = get_state().get('control', {}).get('triggerRt', {})
    check('T-168 PATCH /session/rule', code == 200 and rt2.get('timerStartMs') == t_start and rt2.get('timerMinutes') == 120, rt2)
    req('POST', '/session/stop', {})


# =========================================================
# [0204_019] 규칙 스마트 쾌적 · AUTO 수동 전환 (T-169 ~ T-177)
# =========================================================
_STYLES = ['RELAX', 'BALANCE', 'ACTIVE']


def _brief(sess):
    """판정 실패 출력용 요약 (규칙 전체 JSON 출력 방지)"""
    keys = ('type', 'trigger', 'state', 'presetCode', 'styleCode', 'autoSwitchReason', 'ruleComfort')
    return {k: sess.get(k) for k in keys if k in sess}


def _sess():
    return get_state().get('control', {}).get('session', {})


def _rec_style():
    _, c = req('GET', '/comfort')
    return (c.get('recommend') or {}).get('styleCode', '')


def _other_style(rec):
    for st in _STYLES:
        if st.upper() != str(rec).upper():
            return st
    return 'RELAX'


def _sim_cfg_style():
    """기기에 저장된 motion.sim 스타일 (수동 변경 감지는 이 값과의 차이로 판정)"""
    _, d = req('GET', '/simulation')
    sim = d.get('sim', d) if isinstance(d, dict) else {}
    return str(sim.get('styleCode', ''))


def _user_style(rec):
    """저장값·추천과 모두 다른 사용자 스타일"""
    cfg = _sim_cfg_style().upper()
    for st in ['SLEEP', 'RELAX', 'ACTIVE', 'BALANCE']:
        if st != cfg and st != str(rec).upper():
            return st
    return 'RELAX'


def _rule(level=2, interval=5, enabled=True, extra=None):
    r = {'smartComfort': {'enabled': enabled, 'intervalMin': interval, 'level': level}}
    if extra:
        r.update(extra)
    return r


def _wait_period(label):
    print(f'  … {label}: 평가 1주기 대기 {ARGS.period_wait}s')
    time.sleep(ARGS.period_wait)


def test_t169_preset_level2():
    """T-169: PRESET + level 2 → 1주기 후 스타일 = 추천, 프리셋 유지
    대상: CL_CT10_ControlManager::tickRuleComfort, CL_CT10_ControlManager::applyRuleComfortStyle
    """
    start = _other_style(_rec_style())
    req('POST', '/session/start', {'type': 'PRESET', 'payload': {'presetCode': 'OCEAN', 'styleCode': start, 'rule': _rule(2)}})
    time.sleep(1)
    _wait_period('T-169')
    rec = _rec_style()
    s = _sess()
    rc = s.get('ruleComfort') or {}
    ok = (str(s.get('styleCode', '')).upper() == rec.upper() and s.get('presetCode') == 'OCEAN'
          and str(s.get('autoSwitchReason', '')).startswith('rule_comfort_style:') and rc.get('lastAction') == 'ADJUSTED')
    check('T-169 PRESET level2 스타일 자동 조정', ok, _brief(s))
    req('POST', '/session/stop', {})


def test_t170_preset_level1():
    """T-170: PRESET + level 1 → 스타일 불변, HINT
    대상: CL_CT10_ControlManager::tickRuleComfort
    """
    start = _other_style(_rec_style())
    req('POST', '/session/start', {'type': 'PRESET', 'payload': {'presetCode': 'OCEAN', 'styleCode': start, 'rule': _rule(1)}})
    time.sleep(1)
    _wait_period('T-170')
    rec = _rec_style()
    s = _sess()
    rc = s.get('ruleComfort') or {}
    ok = (str(s.get('styleCode', '')).upper() == start.upper() and rc.get('lastAction') == 'HINT'
          and str(rc.get('recStyle', '')).upper() == rec.upper())
    check('T-170 PRESET level1 추천 알림', ok, _brief(s))
    req('POST', '/session/stop', {})


def test_t171_manual_pause():
    """T-171: level 2 중 /simulation 스타일 변경 → paused, 1주기 후 개입 없음
    대상: CL_CT10_ControlManager::markUserManualChange, CL_CT10_ControlManager::tickRuleComfort
    """
    rec = _rec_style()
    start = _other_style(rec)
    req('POST', '/session/start', {'type': 'PRESET', 'payload': {'presetCode': 'OCEAN', 'styleCode': start, 'rule': _rule(2)}})
    time.sleep(1)
    user_style = _user_style(rec)
    req('POST', '/simulation', {'sim': {'styleCode': user_style}})
    time.sleep(2)
    rc1 = _sess().get('ruleComfort') or {}
    _wait_period('T-171')
    s = _sess()
    rc2 = s.get('ruleComfort') or {}
    ok = rc1.get('paused') is True and rc2.get('paused') is True and rc2.get('lastAction') != 'ADJUSTED' \
        and not str(s.get('autoSwitchReason', '')).startswith('rule_comfort_style:')
    check('T-171 수동 변경 시 일시 중지', ok, _brief(s))
    req('POST', '/session/stop', {})


def test_t172_period_floor():
    """T-172: intervalMin=1 → periodMin 5, nextEvalSec 240~300
    대상: CL_CT10_ControlManager::getRuleComfortPeriodMs
    """
    req('POST', '/session/start', {'type': 'PRESET', 'payload': {'presetCode': 'OCEAN', 'styleCode': 'BALANCE', 'rule': _rule(2, interval=1)}})
    time.sleep(2)
    rc = _sess().get('ruleComfort') or {}
    ok = rc.get('periodMin') == 5 and 240 <= int(rc.get('nextEvalSec', -1)) <= 300
    check('T-172 실효 주기 하한 5분', ok, rc)
    req('POST', '/session/stop', {})


def test_t173_inactive_targets():
    """T-173: level 0 / enabled false / FIXED → active false
    대상: CL_CT10_ControlManager::isRuleComfortActive
    """
    results = []
    for label, body in [
        ('level0', {'type': 'PRESET', 'payload': {'presetCode': 'OCEAN', 'styleCode': 'BALANCE', 'rule': _rule(0)}}),
        ('disabled', {'type': 'PRESET', 'payload': {'presetCode': 'OCEAN', 'styleCode': 'BALANCE', 'rule': _rule(2, enabled=False)}}),
        ('fixed', {'type': 'FIXED', 'payload': {'percent': 40}}),
    ]:
        req('POST', '/session/start', body)
        time.sleep(1)
        rc = _sess().get('ruleComfort') or {}
        results.append((label, rc.get('active')))
        req('POST', '/session/stop', {})
        time.sleep(1)
    check('T-173 대상 아님(active=false)', all(v is False for _, v in results), results)


def test_t174_playlist_level2():
    """T-174: PLAYLIST(프로필 1: OCEAN/SLEEP) + level 2 → 오버라이드 없이 스타일 조정, 스텝 유지
    대상: CL_CT10_ControlManager::tickRuleComfort, CL_CT10_ControlManager::applyRuleComfortStyle
    """
    req('POST', '/session/start', {'type': 'PLAYLIST', 'payload': {'profileId': 1, 'rule': _rule(2)}})
    time.sleep(2)
    _wait_period('T-174')
    rec = _rec_style()
    st = get_state()
    ctl = st.get('control', {})
    s = ctl.get('session', {})
    sim_style = (st.get('sim') or {}).get('styleCode', '')
    ok = ((ctl.get('override') or {}).get('active') is False and s.get('type') == 1
          and str(sim_style).upper() == rec.upper()
          and str(s.get('autoSwitchReason', '')).startswith('rule_comfort_style:'))
    check('T-174 PLAYLIST level2 (스텝 유지)', ok, {'sim.styleCode': sim_style, **_brief(s)})
    req('POST', '/session/stop', {})


def test_t175_restart_keep_rule():
    """T-175: ruleComfortPaused 재시작 → 규칙 승계 + paused
    대상: CL_CT10_ControlManager::startSession
    """
    rule = _rule(2, extra={'timer': {'enabled': True, 'minutes': 90}})
    req('POST', '/session/start', {'type': 'PRESET', 'payload': {'presetCode': 'OCEAN', 'styleCode': 'BALANCE', 'rule': rule}})
    time.sleep(1)
    req('POST', '/session/start', {'type': 'PRESET', 'payload': {'presetCode': 'OCEAN', 'styleCode': 'RELAX', 'rule': rule, 'ruleComfortPaused': True}})
    time.sleep(1)
    s = _sess()
    r = s.get('rule') or {}
    ok = ((r.get('smartComfort') or {}).get('enabled') is True and (r.get('timer') or {}).get('minutes') == 90
          and (s.get('ruleComfort') or {}).get('paused') is True)
    check('T-175 규칙 승계 재시작', ok, _brief(s))
    req('POST', '/session/stop', {})


def test_t176_auto_select_manual():
    """T-176: AUTO_SELECT 중 /simulation 스타일 변경 → trigger 1, type 5 유지, 스타일 유지
    대상: CL_CT10_ControlManager::markUserManualChange, CL_CT10_ControlManager::tickAutoComfort
    """
    req('POST', '/session/start', {'type': 'AUTO_SELECT', 'payload': {'baseType': 'PRESET', 'presetCode': 'OCEAN'}})
    time.sleep(2)
    user_style = _user_style(_rec_style())
    req('POST', '/simulation', {'sim': {'styleCode': user_style}})
    time.sleep(2)
    s1 = _sess()
    ok1 = s1.get('trigger') == 1 and s1.get('type') == 5
    _wait_period('T-176')
    sim_style = (get_state().get('sim') or {}).get('styleCode', '')
    check('T-176 AUTO_SELECT 수동 전환·스타일 유지', ok1 and str(sim_style).upper() == user_style, {'sim.styleCode': sim_style, **_brief(s1)})
    req('POST', '/session/stop', {})


def test_t177_intensity_not_manual():
    """T-177: AUTO_FULL 중 세기만 변경 → trigger 4 유지
    대상: CL_CT10_ControlManager::patchSimFromJson, CL_CT10_ControlManager::markUserManualChange
    """
    req('POST', '/session/start', {'type': 'AUTO_FULL', 'payload': {}})
    time.sleep(2)
    req('POST', '/simulation', {'sim': {'intensity': 55}})
    time.sleep(2)
    s = _sess()
    check('T-177 세기 슬라이더는 수동 전환 아님', s.get('trigger') == 4 and s.get('type') == 4, _brief(s))
    req('POST', '/session/stop', {})


def main():
    print(f'=== Phase 2 E2E Regression ({IP}, suite={ARGS.suite}) ===')
    base = [
        test_t158_pir_pause_resume,
        test_trigger_rt_exposed,
        test_t163_auto_full,
        test_t164_auto_select_preset,
        test_t165_auto_select_playlist,
        test_t166_auto_manual_override,
        test_t167_pir_grace_and_resume_bypass,
        test_t168_patch_session_rule,
    ]
    suite019 = [
        test_t172_period_floor,
        test_t173_inactive_targets,
        test_t175_restart_keep_rule,
        test_t177_intensity_not_manual,
        test_t169_preset_level2,
        test_t170_preset_level1,
        test_t171_manual_pause,
        test_t174_playlist_level2,
        test_t176_auto_select_manual,
    ]
    tests = base if ARGS.suite == 'base' else (suite019 if ARGS.suite == '019' else base + suite019)
    for fn in tests:
        try:
            fn()
        except Exception as e:
            global FAIL
            FAIL += 1
            print(f'[ERROR] {fn.__name__}: {e}')
    print(f'=== Result: PASS={PASS}, FAIL={FAIL} ===')
    sys.exit(0 if FAIL == 0 else 1)


if __name__ == '__main__':
    main()

