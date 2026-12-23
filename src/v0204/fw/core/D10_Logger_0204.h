/*
 * ------------------------------------------------------
 * 소스명   : D10_Logger_0204.h
 * 모듈 약어 : D10
 * 모듈명   : Smart Nature Wind Logger (Serial + WebSocket + RingBuffer)
 * ------------------------------------------------------
 * 기능 요약:
 *  - CL_D10_Logger::log : 레벨(ERROR/WARN/INFO/DEBUG) 필터, 시리얼 ANSI 컬러·타임스탬프·힙 표시 출력
 *  - 순환 버퍼 256건 저장, getLogsAsJson → GET /api/v001/logs
 *  - attachWebSocket / broadcastLog : WS /ws/log 실시간 전송 (클라이언트 없으면 생략)
 *  - begin · setLevel/getLevel · enableTimestamp · enableMemUsage · printBanner
 * 관련 문서:
 *  - API §2.5 · API §9.1
 * 동시성: 호출 태스크에서 직접 실행, 순환 버퍼(s_buffer·s_head·s_count)는 s_bufMux 스핀락으로 보호
 * ------------------------------------------------------
 */

#pragma once

#include <Arduino.h>
#include <ArduinoJson.h>
#include <ESPAsyncWebServer.h>
// [E-6] <LittleFS.h> 제거 (saveToFile 삭제로 불필요)
#include <Stream.h>
#include <stdarg.h>
#include <stdio.h>

// ------------------------------------------------------
// 로그 레벨
// ------------------------------------------------------
typedef enum : uint8_t {
	EN_L10_LOG_NONE	 = 0,
	EN_L10_LOG_ERROR = 1,
	EN_L10_LOG_WARN	 = 2,
	EN_L10_LOG_INFO	 = 3,
	EN_L10_LOG_DEBUG = 4
} EN_L10_LogLevel_t;

// ------------------------------------------------------
// ANSI 색상 코드
// ------------------------------------------------------
#define G_D10_COLOR_RESET  "\033[0m"
#define G_D10_COLOR_RED	   "\033[31m"
#define G_D10_COLOR_YELLOW "\033[33m"
#define G_D10_COLOR_GREEN  "\033[32m"
#define G_D10_COLOR_CYAN   "\033[36m"
#define G_D10_COLOR_WHITE  "\033[37m"

// ------------------------------------------------------
// 로그 엔트리 구조체
// ------------------------------------------------------
typedef struct {
	uint32_t		  timestamp;
	EN_L10_LogLevel_t level;
	char			  message[128];
} ST_D10_LogEntry;

// ------------------------------------------------------
// Logger 클래스
// ------------------------------------------------------
class CL_D10_Logger {
  public:
	static const uint16_t BUFFER_SIZE = 256;

	static void begin(Stream& p_serial = Serial, uint32_t p_baud = 115200) {
		_serial = &p_serial;
		delay(100);
		printBanner();
	}

	static void setLevel(EN_L10_LogLevel_t p_level) {
		_logLevel = p_level;
	}
	static EN_L10_LogLevel_t getLevel() {
		return _logLevel;
	}

	static void enableTimestamp(bool p_enable) {
		_showTimestamp = p_enable;
	}
	static void enableMemUsage(bool p_enable) {
		_showMemUsage = p_enable;
	}

	static void attachWebSocket(AsyncWebSocket* p_ws) {
		s_wsLogs = p_ws;
	}

	static void log(EN_L10_LogLevel_t p_level, const char* p_fmt, ...) {
		if (!_serial || p_level > _logLevel || p_level == EN_L10_LOG_NONE)
			return;

		char	v_buf[256];
		va_list v_args;
		va_start(v_args, p_fmt);
		vsnprintf(v_buf, sizeof(v_buf), p_fmt, v_args);
		va_end(v_args);

		// 순환 버퍼 저장 (s_bufMux 리프 스핀락으로 짧게 보호)
		uint32_t v_ts = millis();
		portENTER_CRITICAL(&s_bufMux);
		uint16_t v_idx			  = (s_head + s_count) % BUFFER_SIZE;
		s_buffer[v_idx].timestamp = v_ts;
		s_buffer[v_idx].level	  = p_level;
		strlcpy(s_buffer[v_idx].message, v_buf, sizeof(s_buffer[v_idx].message));

		if (s_count < BUFFER_SIZE)
			s_count++;
		else
			s_head = (s_head + 1) % BUFFER_SIZE;
		portEXIT_CRITICAL(&s_bufMux);

		// 시리얼 출력
		const char* v_color = _getColor(p_level);
		const char* v_tag	= _getTag(p_level);

		if (_showTimestamp) {
			unsigned long v_ms	  = millis();
			uint32_t	  v_sec	  = v_ms / 1000;
			uint16_t	  v_milli = v_ms % 1000;
			_serial->printf("[%lu.%03u] ", v_sec, v_milli);
		}

		_serial->printf("%s[%s]%s %s\r\n", v_color, v_tag, G_D10_COLOR_RESET, v_buf);

		if (_showMemUsage) {
			uint32_t v_free = ESP.getFreeHeap();
			_serial->printf("   %s(Mem:%luB)%s\r\n", G_D10_COLOR_CYAN, (unsigned long)v_free, G_D10_COLOR_RESET);
		}

		broadcastLog(p_level, v_buf);
	}

	static void broadcastLog(EN_L10_LogLevel_t p_level, const char* p_msg) {
		if (!s_wsLogs || s_wsLogs->count() == 0)
			return; // [BE-P1-5] 클라이언트가 없으면 직렬화 및 textAll 생략 (T-loop 보호)
		JsonDocument v_doc;
		v_doc["ts"]	 = millis();
		v_doc["lv"]	 = (int)p_level;
		v_doc["msg"] = p_msg;
		String v_json;
		serializeJson(v_doc, v_json);
		s_wsLogs->textAll(v_json);
	}

	static void getLogsAsJson(JsonDocument& p_doc) {
		JsonArray v_arr = p_doc["logs"].to<JsonArray>();
		uint16_t  v_head = 0;
		uint16_t  v_count = 0;
		portENTER_CRITICAL(&s_bufMux);
		v_head  = s_head;
		v_count = s_count;
		portEXIT_CRITICAL(&s_bufMux);

		for (uint16_t v_i = 0; v_i < v_count; v_i++) {
			ST_D10_LogEntry v_entry;
			portENTER_CRITICAL(&s_bufMux);
			uint16_t v_idx = (v_head + v_i) % BUFFER_SIZE;
			v_entry		   = s_buffer[v_idx];
			portEXIT_CRITICAL(&s_bufMux);

			JsonObject v_j = v_arr.add<JsonObject>();
			v_j["ts"]	   = v_entry.timestamp;
			v_j["lv"]	   = (int)v_entry.level;
			v_j["msg"]	   = v_entry.message;
		}
	}

	// [E-6] saveToFile() 제거
	//  - W10 라우트에서 미호출 (grep 확인 완료)
	//  - 로그는 /api/v001/logs (getLogsAsJson) + WS /ws/log 실시간 스트림으로만 제공

	static void printBanner() {
		if (!_serial)
			return;
		_serial->println();
		_serial->println(F("------------------------------------------------------"));
		_serial->println(F(" Smart Nature Wind Logger (v0204, WebSocket + RingBuffer)"));
		_serial->println(F("------------------------------------------------------"));
	}

  private:
	static const char* _getColor(EN_L10_LogLevel_t p_level) {
		switch (p_level) {
			case EN_L10_LOG_ERROR:
				return G_D10_COLOR_RED;
			case EN_L10_LOG_WARN:
				return G_D10_COLOR_YELLOW;
			case EN_L10_LOG_INFO:
				return G_D10_COLOR_GREEN;
			case EN_L10_LOG_DEBUG:
				return G_D10_COLOR_CYAN;
			default:
				return G_D10_COLOR_WHITE;
		}
	}

	static const char* _getTag(EN_L10_LogLevel_t p_level) {
		switch (p_level) {
			case EN_L10_LOG_ERROR:
				return "ERR";
			case EN_L10_LOG_WARN:
				return "WRN";
			case EN_L10_LOG_INFO:
				return "INF";
			case EN_L10_LOG_DEBUG:
				return "DBG";
			default:
				return "LOG";
		}
	}

  private:
	static Stream*			 _serial;
	static EN_L10_LogLevel_t _logLevel;
	static bool				 _showTimestamp;
	static bool				 _showMemUsage;

	static AsyncWebSocket*	 s_wsLogs;
	static portMUX_TYPE		 s_bufMux;
	static ST_D10_LogEntry	 s_buffer[BUFFER_SIZE];
	static uint16_t			 s_head;
	static uint16_t			 s_count;
};

// ------------------------------------------------------
// 정적 멤버 정의
// ------------------------------------------------------
inline Stream*			 CL_D10_Logger::_serial		   = nullptr;
inline EN_L10_LogLevel_t CL_D10_Logger::_logLevel	   = EN_L10_LOG_INFO;
inline bool				 CL_D10_Logger::_showTimestamp = true;
inline bool				 CL_D10_Logger::_showMemUsage  = false;

inline AsyncWebSocket*	 CL_D10_Logger::s_wsLogs	   = nullptr;
inline portMUX_TYPE		 CL_D10_Logger::s_bufMux	   = portMUX_INITIALIZER_UNLOCKED;
inline ST_D10_LogEntry	 CL_D10_Logger::s_buffer[BUFFER_SIZE];
inline uint16_t			 CL_D10_Logger::s_head	= 0;
inline uint16_t			 CL_D10_Logger::s_count = 0;
