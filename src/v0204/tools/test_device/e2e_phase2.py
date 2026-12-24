#!/usr/bin/env python3
"""
소스명   : e2e_phase2.py
분류     : 시험
모듈명   : 실기 회귀 자동화 — PIR·AUTO 위임·규칙 스마트 쾌적
기능 요약:
  - --suite base : T-158(PIR ENV_PAUSED·재개), T-163~T-168(AUTO_FULL·AUTO_SELECT 프리셋/플레이리스트·수동 전환·PIR 유예·세션 규칙 PATCH)
  - --suite 019  : T-169~T-177(규칙 스마트 쾌적 레벨·수동 일시정지·주기 하한·비활성 대상·재시작 유지·AUTO_SELECT 수동 전환) —
    5분 평가 주기를 4회 기다리므로 약 30분
  - --suite 020  : T-179~T-185(프로필 단계 진행·휴식 단계·완료 처리·예약 쉼·예약으로 돌아가기·프로필 상한·프리셋 순번 0·추가 응답 id) —
    약 15분. 임시 프로필·예약을 만들고 지우며, 기본 예약과 겹치지 않는 시간대에 실행해야 한다
  - --only T-179,T-180 : 묶음 안에서 지정한 T-ID만 실행
  - 기기 API 키는 환경 변수 SNW_API_KEY로 전달(값은 출력하지 않음)
관련 문서:
  - TEST_PLAN §1.3 · STATE §7.4 · FLOW §7.2 · 0204_020_20 prd_design §4.8
사용:
  python src/v0204/tools/test_device/e2e_phase2.py <DEVICE_IP> [--suite base|019|020|all] [--only T-ID,…] [--period-wait SEC]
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
_ap.add_argument('--suite', choices=['base', '019', '020', 'all'], default='base')
_ap.add_argument('--period-wait', type=int, default=320, help='규칙 평가 1주기 대기(초), 기본 320 = 5분 + 여유')
_ap.add_argument('--only', default='', help='묶음 안에서 실행할 T-ID 목록(쉼표 구분, 예: T-179,T-180)')
ARGS = _ap.parse_args()
# 파이프·리디렉션 시 Windows 기본 인코딩(cp949)으로 한글·기호 출력이 실패하지 않게 고정
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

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
            'rule': {'pirPause': {'enabled': True, 'holdSec': 10}}  # 펌웨어 하한 10초(SPEC §4.2 pirPause.holdSec)
        }
    })
    time.sleep(12)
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


# =========================================================
# [0204_020_20] 결함 선행 수정 — 단계 진행·완료·예약 쉼·돌아가기·프로필 상한·프리셋 순번 (T-179 ~ T-184)
#  - 임시 프로필·예약을 만들고 끝나면 지운다. 프로필 추가가 막히면(상한) 마지막 프로필을 잠시 빌리고 되돌린다
#  - 임시 예약은 기본 예약과 겹치면 추가가 거절된다(요일별 겹침 검증) → 기본 예약이 없는 시간대에 실행
# =========================================================
_RULE_OFF = {
    'timer': {'enabled': False, 'minutes': 0}, 'offTime': {'enabled': False, 'time': ''},
    'tempLow': {'enabled': False}, 'diLow': {'enabled': False},
    'pirPause': {'enabled': False}, 'smartComfort': {'enabled': False},
}
_T020_NO = 9100  # 임시 프로필·예약 번호(profileNo·schNo) 시작값
_ST_IDLE, _ST_PROFILE_RUN, _ST_SCHEDULE_RUN, _ST_AUTOOFF = 0, 2, 3, 5
_RS_USER_PROFILE = 2
_RC_AUTOOFF_TIMER, _RC_USER_STOP = 9, 11


def _req_code(method, path, body=None):
    """HTTP 오류 응답도 (상태 코드, 본문)으로 돌려준다."""
    try:
        return req(method, path, body)
    except urllib.error.HTTPError as e:
        raw = e.read().decode('utf-8', 'replace')
        try:
            return e.code, (json.loads(raw) if raw else {})
        except ValueError:
            return e.code, {'raw': raw[:120]}


def _profiles():
    _, d = req('GET', '/user_profiles')
    return (d.get('userProfiles') or {}).get('profiles') or []


def _schedules():
    _, d = req('GET', '/schedules')
    return d.get('schedules') or []


def _hhmm(m):
    m %= 1440
    return f'{m // 60:02d}:{m % 60:02d}'


def _now_min():
    t = get_state().get('control', {}).get('time') or {}
    if not t.get('valid'):
        raise RuntimeError('기기 시각 미동기(NTP) — 예약 시험 불가')
    return t['hour'] * 60 + t['min']


def _sum020(st):
    """판정 근거 요약: 상태·이유·운전 원천·프로필 모드·예약·세션 미러·시퀀서·출력."""
    c = st.get('control', {})
    s = c.get('session', {})
    prt = (c.get('segment') or {}).get('profileRt') or {}
    sim = st.get('sim') or {}
    return {'state': c.get('stateCode'), 'reason': c.get('reasonCode'), 'runSource': c.get('runSource'),
            'profileMode': c.get('profileMode'), 'schId': (c.get('schedule') or {}).get('schId'),
            'sess': (s.get('type'), s.get('currentStep'), s.get('stepRemainSec')),
            'profileRt': (prt.get('index'), prt.get('onPhase'), prt.get('loopCount')),
            'sim': (sim.get('active'), sim.get('pwmDuty'))}


def _wait_until(pred, timeout, step=3):
    """pred(state)가 참이 될 때까지 기다린다 → (성공 여부, 마지막 state)."""
    end = time.time() + timeout
    st = get_state()
    while True:
        if pred(st):
            return True, st
        if time.time() >= end:
            return False, st
        time.sleep(step)
        st = get_state()


def _sched_running(st, sid):
    c = st.get('control', {})
    return c.get('stateCode') == _ST_SCHEDULE_RUN and (c.get('schedule') or {}).get('schId') == sid


def _reset_after():
    """시험 뒤 정리: 세션 정지, 정지 래치 확인, 프로필 모드 해제(현행 펌웨어의 B3 잔존 상태 복구)."""
    _req_code('POST', '/session/stop', {})
    _req_code('POST', '/control/ack', {})
    _req_code('POST', '/control/mode', {'profileMode': False})
    time.sleep(1)


class _TempProfile:
    """임시 프로필. 추가가 거절되면(상한) 마지막 프로필을 잠시 빌리고, 끝나면 원래 내용으로 되돌린다."""

    def __init__(self, no, name, steps, rule=None):
        self.body = {'profileNo': no, 'name': name, 'enabled': True, 'repeatSegments': False, 'repeatCount': 0,
                     'steps': steps, 'rule': rule or _RULE_OFF}
        self.pid = None
        self.borrowed = None

    def __enter__(self):
        # 준비 도중 오류가 나도 바꾼 것을 되돌린다(with 문은 __enter__가 실패하면 __exit__를 부르지 않음)
        try:
            code, _ = _req_code('POST', '/user_profiles', self.body)
            if code == 201:
                self.pid = -1  # 조회 실패 시 정리 대상 표시
                self.pid = next(p['profileId'] for p in _profiles() if p.get('profileNo') == self.body['profileNo'])
                return self.pid
            last = _profiles()[-1]
            body = dict(self.body, profileNo=last['profileNo'])
            self.borrowed = last
            self.pid = last['profileId']
            code2, d2 = _req_code('PUT', f"/user_profiles/{last['profileId']}", body)
            if code2 != 200:
                self.borrowed = None
                self.pid = None
                raise RuntimeError(f'임시 프로필 준비 실패: 추가 HTTP {code}, 차용 HTTP {code2} {d2}')
            print(f"[NOTE] 프로필 추가 거절(HTTP {code}) - 프로필 {self.pid} '{last.get('name')}' 임시 차용")
            return self.pid
        except Exception:
            self.__exit__(None, None, None)
            raise

    def __exit__(self, *exc):
        _req_code('POST', '/session/stop', {})
        if self.borrowed is not None:
            code, _ = _req_code('PUT', f'/user_profiles/{self.pid}', self.borrowed)
            if code != 200:
                print(f'[WARN] 차용 프로필 {self.pid} 복원 실패 HTTP {code} - 수동 확인 필요')
        elif self.pid is not None:
            for p in _profiles():
                if p.get('profileNo') == self.body['profileNo']:
                    _req_code('DELETE', f"/user_profiles/{p['profileId']}")
        return False


class _TempSchedule:
    """임시 예약(매일, start~end 분). 끝나면 지운다."""

    def __init__(self, no, start_min, end_min, profile_id):
        self.body = {'schNo': no, 'name': f'T020-{no}', 'enabled': True, 'profileId': profile_id,
                     'period': {'days': [1] * 7, 'startTime': _hhmm(start_min), 'endTime': _hhmm(end_min)},
                     'rule': _RULE_OFF}
        self.sid = None

    def __enter__(self):
        code, d = _req_code('POST', '/schedules', self.body)
        if code != 201:
            raise RuntimeError(f"임시 예약 추가 실패 HTTP {code} {d} - {self.body['period']['startTime']}~"
                               f"{self.body['period']['endTime']}이 기본 예약과 겹칠 수 있음(기본 예약이 없는 시간대에 실행)")
        try:
            self.sid = next(s['schId'] for s in _schedules() if s.get('schNo') == self.body['schNo'])
            return self.sid
        except Exception:
            self.__exit__(None, None, None)
            raise

    def __exit__(self, *exc):
        for s in _schedules():
            if s.get('schNo') == self.body['schNo']:
                _req_code('DELETE', f"/schedules/{s['schId']}")
        return False


_STEP_LONG = [{'stepNo': 10, 'durationMin': 30, 'type': 'PRESET', 'presetCode': 'OCEAN', 'styleCode': 'BALANCE'}]


def test_t179_step_progress():
    """T-179: 프로필 단계 진행·휴식 단계·단계 표시 — 1분 PRESET → REST → FIXED
    대상: CL_CT10_ControlManager::tickSegmentSequence, CL_CT10_ControlManager::tickUserProfile
    """
    steps = [{'stepNo': 10, 'durationMin': 1, 'type': 'PRESET', 'presetCode': 'OCEAN', 'styleCode': 'BALANCE'},
             {'stepNo': 20, 'durationMin': 1, 'type': 'REST'},
             {'stepNo': 30, 'durationMin': 1, 'type': 'FIXED', 'fixedSpeed': 40}]
    try:
        with _TempProfile(_T020_NO + 1, 'T179', steps) as pid:
            t_from = int((get_state().get('control', {}).get('system') or {}).get('epochNowMs', 0) // 1000)
            req('POST', '/session/start', {'type': 'PLAYLIST', 'payload': {'profileId': pid, 'rule': _RULE_OFF}})
            idx = lambda st: ((st.get('control', {}).get('segment') or {}).get('profileRt') or {}).get('index')
            ok2, st2 = _wait_until(lambda st: idx(st) == 1, 100)
            check('T-179a 1단계 → 2단계(휴식) 진행', ok2, _sum020(st2))
            if not ok2:
                check('T-179b 휴식 단계 출력 0·표시 2단계', False, '선행 실패(T-179a)')
                check('T-179c 휴식 단계 종료 → 3단계', False, '선행 실패(T-179a)')
                return
            time.sleep(5)
            st2 = get_state()
            s2 = st2.get('control', {}).get('session', {})
            check('T-179b 휴식 단계 출력 0·표시 2단계',
                  (st2.get('sim') or {}).get('active') is False and s2.get('currentStep') == 2
                  and 0 < (s2.get('stepRemainSec') or 0) <= 60, _sum020(st2))
            ok3, st3 = _wait_until(lambda st: idx(st) == 2, 100)
            s3 = st3.get('control', {}).get('session', {})
            check('T-179c 휴식 단계 종료 → 3단계(고정 세기)·표시 3단계',
                  ok3 and s3.get('currentStep') == 3, _sum020(st3))
            t_to = int((st3.get('control', {}).get('system') or {}).get('epochNowMs', 0) // 1000) + 1
            _, summ = _req_code('GET', f'/monitor/session-summary?from={t_from}&to={t_to}')
            check('T-179d 단계 전환 모니터 기록(stepChanges ≥ 2)', (summ.get('stepChanges') or 0) >= 2, summ)
    finally:
        _reset_after()


def test_t180_profile_complete():
    """T-180: 반복 없는 프로필 완료 → 세션 종료·IDLE
    대상: CL_CT10_ControlManager::tickUserProfile, CL_CT10_ControlManager::stopSession
    """
    steps = [{'stepNo': 10, 'durationMin': 1, 'type': 'PRESET', 'presetCode': 'OCEAN', 'styleCode': 'BALANCE'}]
    try:
        with _TempProfile(_T020_NO + 2, 'T180', steps) as pid:
            req('POST', '/session/start', {'type': 'PLAYLIST', 'payload': {'profileId': pid, 'rule': _RULE_OFF}})
            ok, st = _wait_until(lambda st: st.get('control', {}).get('session', {}).get('type') == 0, 110)
            c = st.get('control', {})
            check('T-180 완료 후 세션 종료·운전 원천 해제·IDLE',
                  ok and c.get('runSource') != _RS_USER_PROFILE and c.get('profileMode') is False
                  and c.get('stateCode') in (_ST_IDLE, _ST_SCHEDULE_RUN), _sum020(st))
    finally:
        _reset_after()


def test_t181_schedule_hold():
    """T-181: 예약 구간 안 플레이리스트 정지 → 그 구간 쉼(자동 쾌적도 켜지지 않음) → 다음 예약 실행
    대상: CL_CT10_ControlManager::decideRunSource, CL_CT10_ControlManager::stopSession, CL_CT10_ControlManager::tickAutoComfort
    """
    _, ac0 = req('GET', '/comfort/auto')
    ac_orig = bool(ac0.get('autoComfort'))
    now = _now_min()
    t0 = time.time()
    s1 = (now - 1, now + 3)          # 지금을 포함하는 구간 S1
    s2 = (now + 4, now + 6)          # S1이 끝나고 1분 뒤 시작하는 구간 S2
    try:
        with _TempProfile(_T020_NO + 3, 'T181', _STEP_LONG) as pid, \
                _TempSchedule(_T020_NO + 3, s1[0], s1[1], pid) as sid1, \
                _TempSchedule(_T020_NO + 4, s2[0], s2[1], pid) as sid2:
            req('POST', '/session/start', {'type': 'PLAYLIST', 'payload': {'profileId': pid, 'rule': _RULE_OFF}})
            time.sleep(3)
            req('POST', '/session/stop', {})
            time.sleep(4)
            st = get_state()
            c = st.get('control', {})
            check('T-181a 구간 안 정지 → 쉼(IDLE·USER_STOP)',
                  c.get('stateCode') == _ST_IDLE and c.get('reasonCode') == _RC_USER_STOP, _sum020(st))
            # 자동 쾌적: 켜는 순간 평가 타이머가 0이 되어 곧바로 평가한다(Comfort setAutoComfort)
            _req_code('POST', '/comfort/auto', {'enabled': False})
            _, a = req('POST', '/comfort/auto', {'enabled': True})
            watch_end = time.time() + int(a.get('remainSec') or 0) + 20
            bad = None
            while time.time() < watch_end:
                st = get_state()
                c = st.get('control', {})
                if c.get('session', {}).get('type') != 0 or _sched_running(st, sid1):
                    bad = _sum020(st)
                    break
                time.sleep(3)
            check('T-181b 쉼 동안 예약·자동 쾌적 미기동', bad is None, bad)
            _req_code('POST', '/comfort/auto', {'enabled': ac_orig})
            wait = (s2[0] - now) * 60 + 90 - (time.time() - t0)
            ok, st = _wait_until(lambda st: _sched_running(st, sid2), max(wait, 10), 5)
            check('T-181c 다음 예약(S2) 실행', ok, _sum020(st))
    finally:
        _req_code('POST', '/comfort/auto', {'enabled': ac_orig})
        _reset_after()


def test_t182_release_to_schedule():
    """T-182: 규칙 타이머 정지 + 확인 → 쉼 → '예약으로 돌아가기' 즉시 재개, 플레이리스트 실행 중 돌아가기
    대상: CL_CT10_ControlManager::onTriggerStop, CL_CT10_ControlManager::releaseToSchedule, CL_CT10_ControlManager::ackEventState
    """
    now = _now_min()
    rule = dict(_RULE_OFF, timer={'enabled': True, 'minutes': 1})
    try:
        with _TempProfile(_T020_NO + 5, 'T182', _STEP_LONG) as pid, \
                _TempSchedule(_T020_NO + 5, now - 1, now + 6, pid) as sid:
            req('POST', '/session/start', {'type': 'PLAYLIST', 'payload': {'profileId': pid, 'rule': rule}})
            ok, st = _wait_until(lambda st: st.get('control', {}).get('stateCode') == _ST_AUTOOFF, 100)
            check('T-182a 규칙 타이머 정지(AUTOOFF_STOPPED·AUTOOFF_TIMER)',
                  ok and st.get('control', {}).get('reasonCode') == _RC_AUTOOFF_TIMER, _sum020(st))
            req('POST', '/control/ack', {})
            time.sleep(4)
            st = get_state()
            c = st.get('control', {})
            check('T-182b 확인 후 쉼(IDLE·USER_STOP)',
                  c.get('stateCode') == _ST_IDLE and c.get('reasonCode') == _RC_USER_STOP, _sum020(st))
            req('POST', '/session/schedule-override', {'override': False})
            ok, st = _wait_until(lambda st: _sched_running(st, sid), 15, 2)
            check('T-182c 예약으로 돌아가기 → 예약 즉시 실행', ok, _sum020(st))
            req('POST', '/session/start', {'type': 'PLAYLIST', 'payload': {'profileId': pid, 'rule': _RULE_OFF}})
            time.sleep(3)
            req('POST', '/session/schedule-override', {'override': False})
            ok, st = _wait_until(lambda st: st.get('control', {}).get('session', {}).get('type') == 0
                                 and _sched_running(st, sid), 15, 2)
            check('T-182d 플레이리스트 중 돌아가기 → 세션 종료·예약 실행', ok, _sum020(st))
    finally:
        _reset_after()


def test_t183_profile_cap():
    """T-183: 프로필 상한까지 추가·초과 거절
    대상: CL_C10_ConfigManager::addUserProfilesFromJson
    """
    cap = 10
    before = len(_profiles())
    created = []
    code = None
    try:
        for i in range(cap + 1):
            no = _T020_NO + 20 + i
            body = {'profileNo': no, 'name': f'T183-{i}', 'enabled': False, 'repeatSegments': False, 'repeatCount': 0,
                    'steps': [{'stepNo': 10, 'durationMin': 1, 'type': 'PRESET', 'presetCode': 'OCEAN'}],
                    'rule': _RULE_OFF}
            code, _ = _req_code('POST', '/user_profiles', body)
            if code != 201:
                break
            created.append(no)
        total = len(_profiles())
        check('T-183a 상한 10까지 추가', total == cap, {'before': before, 'created': len(created), 'total': total})
        check('T-183b 상한 초과 추가 거절(400)', code == 400, {'lastCode': code})
    finally:
        for p in _profiles():
            if p.get('profileNo') in created:
                _req_code('DELETE', f"/user_profiles/{p['profileId']}")


def test_t185_create_id():
    """T-185: 예약·프로필 추가 응답 id = 새 항목의 실제 ID(schId·profileId)
    대상: CL_W10_WebAPI::routeSchedules, CL_W10_WebAPI::routeUserProfiles
    """
    now = _now_min()
    sch = {'schNo': _T020_NO + 40, 'name': 'T185', 'enabled': False, 'profileId': 1,
           'period': {'days': [1] * 7, 'startTime': _hhmm(now + 10), 'endTime': _hhmm(now + 11)}, 'rule': _RULE_OFF}
    prof = {'profileNo': _T020_NO + 40, 'name': 'T185', 'enabled': False, 'repeatSegments': False, 'repeatCount': 0,
            'steps': [{'stepNo': 10, 'durationMin': 1, 'type': 'PRESET', 'presetCode': 'OCEAN'}], 'rule': _RULE_OFF}
    try:
        code_s, d_s = _req_code('POST', '/schedules', sch)
        sid = next((s['schId'] for s in _schedules() if s.get('schNo') == sch['schNo']), None)
        check('T-185a 예약 추가 응답 id = schId', code_s == 201 and sid is not None and d_s.get('id') == sid,
              {'code': code_s, 'id': d_s.get('id'), 'schId': sid})
        code_p, d_p = _req_code('POST', '/user_profiles', prof)
        pid = next((p['profileId'] for p in _profiles() if p.get('profileNo') == prof['profileNo']), None)
        check('T-185b 프로필 추가 응답 id = profileId', code_p == 201 and pid is not None and d_p.get('id') == pid,
              {'code': code_p, 'id': d_p.get('id'), 'profileId': pid})
    finally:
        for s in _schedules():
            if s.get('schNo') == sch['schNo']:
                _req_code('DELETE', f"/schedules/{s['schId']}")
        for p in _profiles():
            if p.get('profileNo') == prof['profileNo']:
                _req_code('DELETE', f"/user_profiles/{p['profileId']}")


def test_t184_preset_index0():
    """T-184: 프리셋 순번 0 수정 200, 예약 순번 0 거절 유지, 기본 프리셋 삭제 거절
    대상: CL_W10_WebAPI::routeWindProfileID, CL_W10_WebAPI::routeSchedulesID
    """
    _, wd = req('GET', '/windProfile')
    p0 = ((wd.get('windDict') or {}).get('presets') or [{}])[0]
    body = {k: v for k, v in p0.items() if k != 'idx'}
    code_put, _ = _req_code('PUT', '/windProfile/0', body)     # 같은 값으로 수정 — 내용 변화 없음
    check('T-184a 프리셋 순번 0 수정 200', code_put == 200, {'code': code_put, 'preset': p0.get('code')})
    code_sch, _ = _req_code('PUT', '/schedules/0', {'enabled': True})
    check('T-184b 예약 순번 0 거절 유지(400)', code_sch == 400, {'code': code_sch})
    code_del, _ = _req_code('DELETE', '/windProfile/0')
    check('T-184c 기본 프리셋(OCEAN) 삭제 거절(409)', code_del == 409, {'code': code_del, 'preset': p0.get('code')})
    if code_del == 200:  # 잘못 지워졌으면 복원(끝에 다시 추가)
        code_re, _ = _req_code('POST', '/windProfile', body)
        print(f"[WARN] 기본 프리셋 삭제됨 → 재추가 HTTP {code_re} (순번이 바뀜, 수동 확인 필요)")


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
    suite020 = [
        test_t184_preset_index0,
        test_t183_profile_cap,
        test_t185_create_id,
        test_t179_step_progress,
        test_t180_profile_complete,
        test_t182_release_to_schedule,
        test_t181_schedule_hold,
    ]
    suites = {'base': base, '019': suite019, '020': suite020, 'all': base + suite019 + suite020}
    tests = suites[ARGS.suite]
    if ARGS.only:
        want = {t.strip().upper() for t in ARGS.only.split(',') if t.strip()}
        tests = [fn for fn in tests if (fn.__doc__ or '').split(':', 1)[0].strip().upper() in want]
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

