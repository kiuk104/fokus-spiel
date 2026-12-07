# 궨트 카드 목록 도구

발더스 게이트 3 `tools/` 와 같은 방식: 스크립트가 데이터를 받아 `guide.md` 의 한 섹션을 통째로 교체한다.

1. `python make_cards.py fetch` — 공식 덱 빌더 API(`playgwent.com/<ko|en>/decks/builder/api/search`, 리더는 `?type=1`)에서
   한글·영문 카드 데이터를 받아 `raw_cards_ko.json` 등으로 저장. 마지막에 `_source` 필드 이름을 출력한다.
2. `python make_cards.py build` — 한영 병합 → `cards.json` + `guide.md` 의 `<!-- cards:start -->` ~ `<!-- cards:end -->` 교체
   (처음엔 `## 진행 기록` 바로 앞에 새로 넣음). 진영별 `<details>` 표, 리더 → 보급 높은 순.
3. `python build.py gwent` → `python push.py -m "궨트 카드 목록 갱신"`

- 인자 없이 `python make_cards.py` 면 1+2 한 번에. Gwentfinity 패치가 매달 1일 즈음이라 그 뒤에 한 번 돌리면 된다.
- 필드 이름이 바뀌어 `⚠️ 비어 있는 필드` 경고가 뜨면 `pick()` 후보 목록에 fetch 때 출력된 실제 이름을 추가.
- 카드 그림은 받지 않는다(CDPR 저작물). `raw_*.json` 은 git 에 넣지 않음(.gitignore), `cards.json` 만 커밋.
- 참고: 공식 API 사용법은 nippongwent/GwentCardDataConverter 의 `PatchDownloader.js`.
- 응답 형식(2026-12 확인): 한글 텍스트는 `translations.ko`(name·tooltip·fluff·categories), 진영·종류·등급은 숫자 코드
  (`FACTIONS` `TYPES` `GROUPS` `RARITY` 표 참고). 썸네일은 `preview_img_path.small`, 리더는 `ability_img_path`.
