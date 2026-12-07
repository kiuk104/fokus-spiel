"""궨트 카드 목록 도구 — 공식 덱 빌더 API → guide.md 의 '🃏 카드 목록' 섹션

  python make_cards.py fetch          # playgwent.com 에서 한글·영문 카드 데이터 받기 → raw_*.json
  python make_cards.py build          # raw_*.json → cards.json + guide.md 섹션 교체
  python make_cards.py                # fetch + build 한 번에

API: https://www.playgwent.com/<lang>/decks/builder/api/search  (리더는 ?type=1)
응답은 [{_id, _source:{...}}] 배열. Gwentfinity(밸런스 카운실) 패치가 반영된 현재 값.
카드 그림은 받지 않는다(CDPR 저작물). 이름·수치·효과 텍스트만.
"""
import json, os, re, sys, html, datetime, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
GUIDE = os.path.join(HERE, '..', 'guide.md')
LANGS = ['ko', 'en']
URL = 'https://www.playgwent.com/%s/decks/builder/api/search%s'
START, END = '<!-- cards:start -->', '<!-- cards:end -->'

# ---------------------------------------------------------------- fetch
def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (fokus-spiel card list)',
                                               'Accept': 'application/json'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)

def hits(d):
    """응답이 배열이든 {hits:{hits:[...]}} 든 카드 배열로."""
    if isinstance(d, list): return d
    for k in ('hits', 'cards', 'data', 'results'):
        if isinstance(d, dict) and k in d: return hits(d[k])
    return []

def fetch():
    for lang in LANGS:
        for kind, q in (('cards', ''), ('leaders', '?type=1')):
            d = hits(get(URL % (lang, q)))
            p = os.path.join(HERE, 'raw_%s_%s.json' % (kind, lang))
            json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            print('%-28s %4d장' % (os.path.basename(p), len(d)))
    sample = json.load(open(os.path.join(HERE, 'raw_cards_ko.json'), encoding='utf-8'))
    if sample:
        src = sample[0].get('_source', sample[0])
        print('\n_source 필드:', ', '.join(sorted(src)))

# ---------------------------------------------------------------- build
def pick(src, *keys):
    """필드 이름이 버전마다 달라서 후보를 차례로 본다. 'a.b' 는 중첩."""
    for k in keys:
        v = src
        for part in k.split('.'):
            v = v.get(part) if isinstance(v, dict) else None
        if v not in (None, '', []): return v
    return None

def text(v):
    if v is None: return ''
    if isinstance(v, dict): v = pick(v, 'ko', 'ko-kr', 'en', 'en-us', 'name', 'text') or ''
    if isinstance(v, list): return ' · '.join(text(x) for x in v if text(x))
    v = re.sub(r'<[^>]+>', '', str(v))
    return re.sub(r'\s+', ' ', html.unescape(v)).strip()

def card(row, leader=False):
    s = row.get('_source', row)
    return {
        'id':        str(row.get('_id') or pick(s, 'id', 'card_id', 'cardId') or ''),
        'name':      text(pick(s, 'name', 'localizedName', 'title')),
        'faction':   text(pick(s, 'faction', 'faction_name', 'factionName', 'slug_faction')),
        'faction2':  text(pick(s, 'faction_secondary', 'secondary_faction', 'faction2')),
        'type':      '리더' if leader else text(pick(s, 'type', 'card_type', 'cardType', 'category')),
        'tier':      text(pick(s, 'rarity', 'tier', 'color', 'card_group', 'border')),
        'power':     pick(s, 'power'),
        'armor':     pick(s, 'armor'),
        'provision': pick(s, 'provisions_cost', 'provision', 'provisions'),
        'tags':      text(pick(s, 'categories', 'category_names', 'tags', 'primary_category')),
        'ability':   text(pick(s, 'ability', 'tooltip', 'description', 'ability_html', 'text')),
        'flavor':    text(pick(s, 'flavor', 'fluff', 'flavor_text')),
        'set':       text(pick(s, 'set', 'card_set', 'expansion', 'availability')),
    }

def load(kind, lang):
    p = os.path.join(HERE, 'raw_%s_%s.json' % (kind, lang))
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []

def merge():
    out = {}
    for kind in ('leaders', 'cards'):
        ko = {c['id']: c for c in (card(r, kind == 'leaders') for r in load(kind, 'ko'))}
        en = {c['id']: c for c in (card(r, kind == 'leaders') for r in load(kind, 'en'))}
        for cid in list(ko) + [i for i in en if i not in ko]:
            c = dict(en.get(cid) or {}); c.update({k: v for k, v in (ko.get(cid) or {}).items() if v not in (None, '')})
            c['name_en'] = (en.get(cid) or {}).get('name', '')
            c['faction_en'] = (en.get(cid) or {}).get('faction', '')
            out[cid] = c
    return list(out.values())

FACTION_ORDER = ['Northern Realms', 'Monsters', 'Nilfgaard', "Scoia'tael", 'Skellige', 'Syndicate', 'Neutral']

def esc(x): return html.escape('' if x is None else str(x))

def section(cards, date):
    groups = {}
    for c in cards: groups.setdefault(c['faction_en'] or c['faction'] or '기타', []).append(c)
    order = [f for f in FACTION_ORDER if f in groups] + sorted(f for f in groups if f not in FACTION_ORDER)
    head = ('<table><thead><tr><th>한글 이름</th><th>영문 이름</th><th>종류</th><th>등급</th>'
            '<th>전투력</th><th>보급</th><th>태그</th><th>효과</th></tr></thead><tbody>%s</tbody></table>')
    parts = ['## 🃏 카드 목록 (%s)\n' % date,
             '공식 덱 빌더 데이터로 만든 전체 카드 목록이에요(Gwentfinity 패치 반영, 총 %d장). '
             '진영별로 접혀 있고, 리더 → 보급 비용 높은 순. 페이지 검색(Ctrl+F)으로 키워드를 찾으면 돼요. '
             '갱신은 `src/gwent/tools/make_cards.py`.\n' % len(cards)]
    for f in order:
        cs = sorted(groups[f], key=lambda c: (c['type'] != '리더', -(c['provision'] or 0), c['name']))
        rows = ''.join(
            '<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
                esc(c['name']), esc(c['name_en'] if c['name_en'] != c['name'] else ''), esc(c['type']),
                esc(c['tier']), esc(c['power'] if c['power'] not in (None, 0) or c['type'] in ('유닛', 'Unit') else ''),
                esc(c['provision']), esc(c['tags']), esc(c['ability'])) for c in cs)
        name = groups[f][0]['faction'] or f
        label = name if name == f else '%s (%s)' % (name, f)
        parts.append('<details><summary><b>%s</b> — %d장</summary>\n\n%s\n\n</details>\n' % (esc(label), len(cs), head % rows))
    return '\n'.join(parts)

def splice(sec):
    g = open(GUIDE, encoding='utf-8').read()
    block = '%s\n%s\n%s' % (START, sec, END)
    if START in g:
        g = re.sub(re.escape(START) + r'.*?' + re.escape(END), lambda m: block, g, flags=re.S)
    else:  # 처음이면 '## 진행 기록' 바로 앞에 넣는다
        g = g.replace('## 진행 기록', block + '\n\n## 진행 기록', 1)
    open(GUIDE, 'w', encoding='utf-8').write(g)

def build():
    cards = merge()
    if not cards: sys.exit('raw_*.json 이 없어요. 먼저 python make_cards.py fetch')
    json.dump(cards, open(os.path.join(HERE, 'cards.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    missing = [k for k in ('name', 'faction', 'provision', 'ability') if not any(c.get(k) for c in cards)]
    if missing: print('⚠️ 비어 있는 필드:', ', '.join(missing), '— make_cards.py 의 pick() 후보에 실제 필드명을 추가하세요')
    splice(section(cards, datetime.date.today().isoformat()))
    print('cards.json %d장 → guide.md 카드 목록 섹션 갱신' % len(cards))

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if cmd in ('fetch', 'all'): fetch()
    if cmd in ('build', 'all'): build()
