/*
 * ------------------------------------------------------
 * 소스명   : A20_Const_Wifi_0204.h
 * 모듈 약어 : A20
 * 모듈명   : Smart Nature Wind Wi-Fi 설정 타입
 * ------------------------------------------------------
 * 기능 요약:
 *  - EN_A20_WIFI_MODE_t (AP/STA/AP_STA), ST_A20_WifiCredentials_t, ST_A20_WifiConfig_t (cfg_wifi JSON 대응)
 * 관련 문서:
 *  - SPEC §4.1 · API §3.1
 * ------------------------------------------------------
 */


#pragma once
#include <Arduino.h>

#include "A20_Const_Const_0204.h"


typedef enum : uint8_t {
    EN_A20_WIFI_MODE_AP     = 0,
    EN_A20_WIFI_MODE_STA    = 1,
    EN_A20_WIFI_MODE_AP_STA = 2,
} EN_A20_WIFI_MODE_t;

// ------------------------------------------------------
// WIFI 설정 (cfg_wifi_xxx.json) : camelCase 정합
//   wifi.wifiMode, wifi.wifiModeDesc
//   wifi.ap{ssid,pass}
//   wifi.sta[]{ssid,pass}
// -----------------------------------------------------
typedef struct {
    char ssid[A20_Const::LEN_SSID];
    char pass[A20_Const::LEN_PASS];
} ST_A20_WifiCredentials_t;


typedef struct {
    EN_A20_WIFI_MODE_t wifiMode;
    char               wifiModeDesc[48];

    ST_A20_WifiCredentials_t ap;

    ST_A20_WifiCredentials_t sta[A20_Const::MAX_STA_NETWORKS];
    uint8_t             staCount; // 파싱 시 채움
} ST_A20_WifiConfig_t;
