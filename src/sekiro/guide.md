# 세키로 수련 노트

> 📝 개인 공략 노트예요. 막힌 보스나 질문을 물어보면 답과 진행 결과가 여기에 Q1, Q2… 순서로 쌓여요.

---

# 🖥️ PART 1 — 기술 세팅

## 세이브 · 설정

### 세이브 파일 백업 (2026-12-07)

세키로는 **수동 저장이 없고 자동 저장만** 된다. 게임 안에서 "보스 전에 저장해 두고 다시 불러오기"는 불가능하다.

- **게임 안에서 할 수 있는 것**: 보스방 직전 조각상(귀불, Sculptor's Idol)을 먼저 활성화하고 쉬어 두면, 죽어도 거기서 다시 시작한다.
- **사망 손실 줄이기**: 회생(Resurrection)을 다 쓰고 죽으면 센(Sen)과 경험치 절반을 잃는다(Unseen Aid 가 발동하면 안 잃음 — 한글 명칭 확인 필요). 보스 전에 센은 상인에게서 돈 주머니(Coin Purse)로 바꾸고, 스킬 포인트는 미리 찍어 둔다.
- **PC 세이브 파일 위치**: `%APPDATA%\Sekiro\<숫자 폴더>\S0000.sl2`
  (탐색기 주소창에 `%APPDATA%\Sekiro` 를 붙여 넣으면 바로 열린다. 숫자 폴더는 Steam 계정 ID)

**백업 · 복원 순서**
1. 게임을 **완전히 끈 상태**(또는 타이틀 화면)에서 `S0000.sl2` 를 다른 폴더에 복사한다. 이름에 날짜·위치를 붙여 두면 편하다. 예: `S0000_겐이치로앞.sl2`
2. 되돌리고 싶을 때는 게임을 끄고, 백업본 이름을 다시 `S0000.sl2` 로 바꿔 원래 폴더에 덮어쓴다.
3. 게임을 켠 채로 덮어쓰면 자동 저장이 다시 덮어쓰니 반드시 끈 뒤에 한다.
- Steam 클라우드가 예전 파일로 되돌려 놓는 경우가 있다. 복원했는데 그대로면 Steam → 세키로 속성 → 일반 → "Steam 클라우드에 저장" 을 잠시 끈다. (확인 필요)

## 보스 연습 방법

### 강자의 기억 (Reflection of Strength) — 공식 기능

2020-10-29 무료 업데이트(GOTY 업데이트)로 추가된 보스 재대결 기능. 모드가 필요 없다.

- **어디서**: **아무 조각상(귀불)** 에서 메뉴로 들어간다. 황폐한 절(Dilapidated Temple)에 갈 필요 없음.
- **조건**: 그 회차에서 **한 번 처치해서 "기억(Memory)"을 얻은 보스만** 다시 싸울 수 있다. 처음 깨는 보스 연습용은 아니다.
- 기억 안에서는 공격력이 고정값으로 맞춰지고, 쓴 소모품·형대(Spirit Emblem)는 끝나면 돌려받는다. 죽어도 손실 없음.
- 같은 업데이트로 **강자의 시련(Gauntlet of Strength, 한글 명칭 확인 필요)** — 목숨 하나로 보스를 연달아 잡는 보스 러시 — 과 의상 3종(아시나·수라·텐구, 외형만)이 추가됐다.

### Sekiro Practice Tool (veeenu / johndisandonato) — PC 모드

스피드런 연습용 무료 툴. 게임 위에 오버레이로 뜬다. 모든 패치 버전과 호환(README 기준). 처음 깨는 보스를 반복 연습할 때 가장 편하다.

**준비**
- 최신 릴리스 zip 을 받는다: GitHub `veeenu/sekiro-practice-tool` → Releases (2026-12 기준 v0.6.0, `jdsd_sekiro_practice_tool.zip`).
- **Steam 이 켜져 있어야** 한다(오프라인 모드는 괜찮음). 정품만 지원.
- 백신(Windows Defender 포함)이 막으면 툴 폴더를 예외(허용 목록)에 추가한다.
- 쓰기 전에 위의 방법으로 **세이브를 백업**해 둔다. 세키로는 온라인 요소가 거의 없어 밴 걱정은 적다. (확인 필요: 공식 입장은 없음)

**실행 방법 1 — 단독 실행(추천, 게임 폴더를 안 건드림)**
1. zip 을 아무 데나 압축 해제
2. 세키로 실행
3. `jdsd_sekiro_practice_tool.exe` 더블클릭 → 게임 위에 툴이 뜬다. `0` 키로 창 열기/닫기.

**실행 방법 2 — 설치형**
1. `jdsd_sekiro_practice_tool.dll` 이름을 `dinput8.dll` 로 바꾼다(파일 확장자 표시 켜고).
2. `dinput8.dll` 과 `jdsd_sekiro_practice_tool.toml` 을 `sekiro.exe` 가 있는 게임 폴더에 넣는다.
3. 게임을 켜고 **오른쪽 Shift 를 몇 초 누르고 있으면** 툴이 로드된다. 안 누르면 평소처럼 실행.
- 제거: 게임 폴더에서 `dinput8.dll` 과 `.toml` 을 지운다.

**보스 반복 연습 루틴** (단축키는 `.toml` 기본값. 버전에 따라 다를 수 있으니 `.toml` 파일에서 확인)
1. 보스방 안개문 앞에 서서 **위치 저장**: `오른Shift+H` (J·K 슬롯도 있음)
2. 죽거나 다시 하고 싶으면 **위치 불러오기**: `H` → 바로 보스방 앞으로 순간이동
3. 그 밖의 기본 단축키
   - `1` 소모품·회생 소모 없음 / `3` 플레이어 죽지 않음(패턴 구경용)
   - `6` 모두 데미지 없음 / `7` 적 AI 정지 / `8` 게임 속도 0.5·1·2·5배 전환(느리게 보며 타이밍 익히기)
   - `O` 세이브 파일 관리자(세이브 슬롯을 저장·불러오기) / `P` 바로 타이틀로 나가기
- 연습이 끝나면 무적·속도 같은 플래그를 꼭 끄고 실제 도전을 한다.

## 그래픽 · 컨트롤러 세팅

### 패드 설정 — 레이저 울버린 V3 프로 8K PC (2026-10-16)

**세키로 기본 조작(Xbox 레이아웃)**
LT 갈고리(Grappling Hook) / LB 튕겨내기(Deflect), 길게 가드 / RT 의수 인술(Prosthetic Tool) 사용 / RB 공격 / A 점프 / B 스텝 회피(Step Dodge), 길게 달리기 / X 행동·줍기 / Y 의수 인술 전환 / 십자키 위 아이템 사용, 좌우 아이템 전환, 아래 엿듣기 / 왼스틱 누름 웅크리기 / 오른스틱 누름 록온 / LB+RB 유파 기술(Combat Arts)

**원칙**: 오른손 엄지에 몰린 A(점프)·B(회피)·Y(의수 전환)를 뒷면 패들로 빼서 엄지를 카메라 스틱에서 떼지 않게 한다. 패들은 "기존 버튼 복사"라서 게임 내 키 설정은 손대지 않는다(기준은 Razer Synapse 4 한 곳).

**Synapse 4 프로파일 `Function(○) + Y : Sekiro`**

| 버튼 | 매핑 | 용도 |
|---|---|---|
| M1 (왼쪽 위) | A | 점프 — 하단 쓸기 위험 공격(Perilous Attack) 뛰어넘기 |
| M2 (오른쪽 위) | B | 스텝 회피 — 간파(Mikiri Counter) 입력 |
| M3 (왼쪽 가운데) | Y | 의수 인술 전환 |
| M4 (오른쪽 가운데) | RB (오른쪽 범퍼) | 공격. 록온(오른스틱 누름)으로 바꾸는 것도 고려 |
| M5 · M6 (아래) | 비활성 | 익숙해지면 십자키 위(아이템) / 왼스틱 누름(웅크리기) 후보 |

- 폴링레이트 1000 Hz, 십자키 8-WAY.
- 트리거: 세키로는 RT·LT가 디지털 입력이라 헤어 트리거(뒷면 트리거 스톱 잠금)로 짧게 끊어도 됨.
- 온보드 프로파일은 4개(○+A/B/X/Y)가 최대. 현재 A 붉은사막 / B Dark Souls1 / X 스트리트파이터5 / Y Sekiro. 더 필요하면 슬롯을 덮어쓰거나 장르별로 묶는다(다크소울은 M1=A, M2=B 그대로 써도 손해 없음).
- 드롭다운 전환이 1번으로 되돌아가면 ○+Menu+X(Xbox 모드) → ○+Menu+A(PC 모드)로 재인식시킨다.
- Steam 입력(Steam Input)이 끼어들어 버튼이 중복되면 Steam → 세키로 속성 → 컨트롤러 → "Steam 입력 사용 안 함". (확인 필요: 실제 게임에서 중복 여부)

---

# 🎮 PART 2 — 게임플레이 가이드

## 전투 기본

아직 기록이 없어요.

## 의수 인술 · 스킬

아직 기록이 없어요.

## 진행 기록

아직 기록이 없어요.

## 참고 자료

- [veeenu/sekiro-practice-tool (GitHub)](https://github.com/veeenu/sekiro-practice-tool) — Practice Tool 설치·실행법, 기본 단축키(`.toml`)
- [Activision 지원 — Boss rematches, gauntlet and more added to Sekiro](https://support.activision.com/sekiro/articles/boss-rematches-gauntlet-and-more-added-to-sekiro) — 강자의 기억·시련, 아무 조각상에서 이용
- [Activision 블로그 — The Game of the Year Free Update is Here (2020-10)](https://blog.activision.com/sekiro/2020-10/The-Game-of-the-Year-Free-Update-is-Here)
- [Sekiro Wiki (Fandom) — Reflection of Strength](https://sekiro-shadows-die-twice.fandom.com/wiki/Reflection_of_Strength)
- [Fextralife — Sekiro Controls](https://sekiroshadowsdietwice.wiki.fextralife.com/Controls) — 기본 조작표
- [Razer — Wolverine V3 Pro 8K PC 제품 페이지](https://www.razer.com/mena-en/gaming-controllers/razer-wolverine-v3-pro-8k-pc) — 온보드 프로파일 4개
- [Razer Insider — 프로파일 전환 단축키](https://insider.razer.com/console-peripherals-11/no-profile-switch-on-wolverine-v3-75641)
- [Razer Insider — Synapse 4 프로파일 인식 문제](https://insider.razer.com/razer-support-45/wolverine-v3-pro-synapse-4-profiles-78486)
