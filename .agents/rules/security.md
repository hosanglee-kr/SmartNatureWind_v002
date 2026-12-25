# 보안 및 비밀키 비노출 규칙

1. **파일 열람·검색 금지**: `src/v0204/.env/.gemini_key`, `src/v0204/.env/.wifi_secrets.json` 및 `.pio/` 내 빌드 바이너리(`littlefs.bin`)는 어떤 에이전트(Antigravity, Claude Code 등)도 `read_file`, `grep`, `cat`, `type`, `Get-Content` 등으로 읽거나 검색하지 않는다.
2. **명령 실행·API·로그 노출 금지**:
   - 터미널(`run_command`)에서 `.gemini_key` 내용이나 `AIza...` 패턴을 출력할 수 있는 명령을 실행하지 않는다.
   - 보드 REST API(`GET /api/v001/system` 등) 응답에 `geminiApiKey`가 포함될 수 있는 경우 전체 JSON을 그대로 출력하지 않고, 상태 확인이 필요하면 키 필드를 마스킹하거나 제외한다.
   - `pio_gzip_0204.py` 등 빌드 스크립트에서도 키 값 자체는 절대 로그에 출력하지 않는다.
3. **대화창 출력 금지**: 어떤 상황에서도 실제 API 키 문자열을 대화창·아티팩트·커밋 메시지에 출력하지 않는다.
4. **템플릿 참조**: 구조 확인이 필요할 때는 공개 템플릿인 `src/v0204/.env/.gemini_key.example`, `src/v0204/.env/.wifi_secrets.json.example`만 참조한다.
5. **buildfs 임시 주입 키 관리 (0204_017)**:
   - `buildfs`/`uploadfs` 실행 중 `pio_gzip_0204.py`가 `src/v0204/fe/dist/json/cfg_system_0204.json`(Gemini 키)과 `cfg_wifi_0204.json`(Wi‑Fi 비밀번호, `.env/.wifi_secrets.json` 원천)에 비밀값을 임시 주입하고 종료 후 복원한다. `fe/dist/`는 Git 추적 대상이므로, 빌드가 중단되었다면 커밋 전에 `git checkout -- src/v0204/fe/dist/json/`으로 복원한다.
   - Wi‑Fi 비밀번호는 원본 `fe/src/json/cfg_wifi_0204.json`에 넣지 않는다(빈 값 유지). 새 네트워크는 `.env/.wifi_secrets.json`의 `sta` 맵에 `"SSID": "비밀번호"`로 추가한다.
   - 키 검사는 `python src/v0204/tools/test_unit/check_offline_secrets_0204.py`(전체) / `--staged`(커밋 대상)로 수행하며, 위반 시 값이 아닌 `파일:라인 키=<masked len=N>`만 보고한다. 이 검사는 빌드 훅 내부에서는 실행하지 않는다(주입 직후 상태는 정상 동작).
   - 오프라인 ZIP(`dist/*.zip`)의 `cfg_system_0204.json`(`geminiApiKey`)·`cfg_wifi_0204.json`(`pass`)은 비밀값이 마스킹된 사본으로 기록된다.
   - 도구 실행 산출물(`src/v0204/tools/.tmp/`)과 로그에 키 값을 남기지 않는다.
