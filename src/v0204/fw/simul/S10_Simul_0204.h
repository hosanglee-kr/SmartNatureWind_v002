/*
 * ------------------------------------------------------
 * 소스명   : S10_Simul_0204.h
 * 모듈 약어 : S10
 * 모듈명   : Smart Nature Wind 풍속 시뮬레이션 Manager (선언)
 * ------------------------------------------------------
 * 기능 요약:
 *  - CL_S10_Simulation : 자연풍 시뮬레이션 엔진 (Phase / 난류 / 돌풍 / 열기포 / 관성)
 *  - PWM 제어기(CL_P10_PWM) 연동으로 풍속 → PWM Duty 변환
 *  - 해석 결과(ST_A20_ResolvedWind_t)·PresetCode + StyleCode 기반 파라미터 적용
 *  - 최근 60초 풍속 이력·평균 캐시, 120샘플 Chart 버퍼(1Hz) 및 JSON 직렬화(diffOnly 지원)
 *  - Phase 변화·급격한 풍속 변화 시 CT10_markDirtyFromSim으로 WS 브로드캐스트 요청
 * 관련 문서:
 *  - STATE §3 · SPEC §3.4 · CONTRACT §3.1
 * 동시성: S10::_recursiveMutex, config 접근(tick·toChartJson의 motion.timing)은 CT10::s_stateMutex 보유 하에서만
 * 참고:
 *  - 새 호출 경로(W10 직접 호출 등)는 config 스냅샷을 쓰거나 CT10::s_stateMutex를 먼저 획득한다
 * ------------------------------------------------------
 */

#pragma once

#include <Arduino.h>
#include <ArduinoJson.h>
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>
#include <string.h>

#include <cmath>

#include "A20_Const_0204.h"
#include "C10_Config_0204.h"
#include "D10_Logger_0204.h"
#include "P10_PWM_ctrl_0204.h"
#include "S20_WindSolver_0204.h"   // [U-004] override S20
#include "S10_Simul_Const_0204.h"

// ------------------------------------------------------
// S10 -> CT10 Dirty bridge (forward decl only)
// ------------------------------------------------------
extern void CT10_markDirtyFromSim(const char* p_key);



// ======================================================
// CL_S10_Simulation
// ======================================================
class CL_S10_Simulation {
  public:
	// ------------------ 상태/파라미터 ------------------
	bool				 active				 = false;
	bool				 fanPowerEnabled	 = true;

	float				 currentWindSpeed	 = 3.6f;
	float				 targetWindSpeed	 = 3.6f;

	char				 presetCode[24]		 = { 0 };
	char				 styleCode[24]		 = { 0 };

	// C10 해석 결과 기반 파라미터
	float				 userIntensity		 = 70.0f;  // (0~100)
	float				 userVariability	 = 50.0f;  // (0~100)
	float				 userGustFreq		 = 45.0f;  // (0~100)
	float				 minFanPct			 = 10.0f;  // (0~100)
	float				 fanLimitPct		 = 90.0f;  // (0~100)

	float				 turbLenScale		 = 40.0f;
	float				 turbSigma			 = 0.5f;
	float				 thermalStrength	 = 2.0f;
	float				 thermalRadius		 = 18.0f;

	// Phase 상태
	EN_A20_WindPhase_t	 phase				 = EN_A20_WIND_PHASE_NORMAL;
	float				 phaseStartSec		 = 0.0f;	// [s]
	float				 phaseDurationSec	 = 120.0f;	// [s]
	float				 phaseMinWind		 = 2.0f;
	float				 phaseMaxWind		 = 6.0f;

	// Preset 기반 범위/확률 (applyPresetCore에서 설정됨)
	float				 baseMinWind		 = 1.8f;
	float				 baseMaxWind		 = 5.5f;

	// -------------------- 중요: 확률 의미 정규화 --------------------
	// gustProbBase / thermalFreqBase는 "Tick당 확률"이 아니라,
	// "초당 발생률(rate, 1/sec)"로 정의한다.
	// - 구현부에서는 평가 간격(dtSec)에 따라
	//   P = 1 - exp(-ratePerSec * dtSec) 로 자동 보정해야 한다.
	float				 gustProbBase		 = 0.040f;	// [1/sec] 돌풍 기본 발생률(초당)
	float				 gustStrengthMax	 = 2.1f;	// [-]     돌풍 최대 강도 배율
	float				 thermalFreqBase	 = 0.022f;	// [1/sec] 열기포 기본 발생률(초당)
	// ----------------------------------------------------------------

	// 난류(스펙트럼) 상태
	float				 spectralEnergyBuf	 = 0.0f;
	float				 spectralPhaseAcc	 = 0.0f;
	float				 turbTimeScale		 = 5.0f;

	// 돌풍 상태
	bool				 gustActive			 = false;
	float				 gustStartSec		 = 0.0f;  // [s]
	float				 gustDuration		 = 3.0f;  // [s]
	float				 gustIntensity		 = 1.0f;
	unsigned long		 lastGustCheckMs	 = 0;

	// 열기포 상태
	bool				 thermalActive		 = false;
	float				 thermalStartSec	 = 0.0f;  // [s]
	float				 thermalDuration	 = 8.0f;  // [s]
	float				 thermalContribution = 0.0f;
	unsigned long		 lastThermalCheckMs	 = 0;

	// 관성/업데이트
	float				 windChangeRate		 = 0.12f;
	float				 windMomentum		 = 0.0f;
	unsigned long		 lastUpdateMs		 = 0;

	// 최근 풍속 샘플 저장
	static const uint8_t HISTORY_SIZE		 = 60;	// [sample] 1Hz 기준 60초
	float				 history[HISTORY_SIZE];
	uint8_t				 historyIndex  = 0;
	uint8_t				 historyCount  = 0;
	float                 avgWindCached = 0.0f;
    // [b-1] O(1) 평균 유지용 running sum
	float                 sumWindHistory = 0.0f;

	 struct ST_ChartEntry {
		uint64_t      timestamp;   // [Epoch] epoch ms (SNTP sync 후)
	    float         wind_speed;
	    float         target_wind; // [신규] 목표 풍속 (Target vs Actual 차트용)
	    float         pwm_duty;
	    float         intensity;
	    float         variability;
	    float         turbulence_sigma;
	    uint8_t       preset_index;
	    bool          gust_active;
	    bool          thermal_active;
	};
	
	// [b-2] deque → ring buffer (힙 단편화 제거)
	static const uint8_t CHART_CAPACITY = 120;
	
	// (static 멤버 정의로 이관)
	static ST_ChartEntry s_chartBuffer[CHART_CAPACITY];
	static uint8_t       s_chartHead;
	static uint8_t       s_chartCount;
	static unsigned long s_lastChartLogMs;
	static unsigned long s_lastChartSampleMs;

  public:
	void begin(CL_P10_PWM& p_pwm);
	void stop();
	void resetDefaults();
	
	void reapplyPresetCore() {
	    applyPresetCore(presetCode);
	    initPhaseFromBase();
	}

	void tick();
	void applyResolvedWind(const ST_A20_ResolvedWind_t& p_resolved);

	bool patchFromJson(const JsonDocument& p_doc);

	void toJson(JsonDocument& p_doc);
	void toChartJson(JsonDocument& p_doc, bool p_diffOnly = false);

  private:

	CL_P10_PWM*				  	_pwm		  		= nullptr;

	const ST_A20_FanConfig_t* 	_fanCfgSnap 		= nullptr;
	SemaphoreHandle_t 			_recursiveMutex 	= nullptr;

	// [U-004] override
	ST_A20_SegmentOverride_t 	_overrideState 		= { false, -1.0f, -1.0f, -1.0f };
	
	unsigned long			  	_tickNowMs  	= 0;
	float					  	_tickNowSec 	= 0.0f;

	void applyFan(float p_pct);
	void applyPresetCore(const char* p_code);
	void initPhaseFromBase();
	void updatePhase();
	void calcTurb(float p_dt);
	void calcThermalEnvelope();
	void updateGust();
	void updateThermal();
	void generateTarget();

	void _updateWindHistory(float p_speed);
	float _getAvgWindFast() const;
};
