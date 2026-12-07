"""궨트 카드 목록 도구 — 공식 덱 빌더 API → guide.md 의 '🃏 카드 목록' 섹션

  python make_cards.py fetch          # playgwent.com 에서 한글·영문 카드 데이터 받기 → raw_*.json
  python make_cards.py build          # raw_*.json → cards.json + guide.md 섹션 교체
  python make_cards.py                # fetch + build 한 번에

API: https://www.playgwent.com/<lang>/decks/builder/api/search  (리더는 ?type=1)
응답은 [{_id, _source:{...}}] 배열. Gwentfinity(밸런스 카운실) 패치가 반영된 현재 값.
카드 그림은 내려받지 않고, 응답에 든 공식 이미지 주소로 썸네일만 링크한다(저장소에 복사 안 함).
"""
import json, os, re, sys, html, datetime, urllib.request
from urllib.parse import urljoin

HERE = os.path.dirname(os.path.abspath(__file__))
GUIDE = os.path.join(HERE, '..', 'guide.md')
LANGS = ['ko', 'en']
BASE = 'https://www.playgwent.com/'
URL = BASE + '%s/decks/builder/api/search%s'
START, END = '<!-- cards:start -->', '<!-- cards:end -->'
NOTICE = ('> ℹ️ 이 카드 목록은 비공식 팬 작품이며 CD PROJEKT RED의 승인·보증을 받지 않았어요. '
          'GWENT®와 카드 이미지·텍스트의 권리는 CD PROJEKT S.A.에 있어요. '
          '썸네일은 playgwent.com 의 공식 이미지를 그대로 불러와 보여 줍니다(이 위키에 저장하지 않음).\n')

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
        img = find_image(src)
        print('이미지 주소 예:', img or '(못 찾음 — IMAGE_KEYS 에 필드명을 추가하세요)')

# ---------------------------------------------------------------- build
def pick(src, *keys):
    """필드 이름이 버전마다 달라서 후보를 차례로 본다. 'a.b' 는 중첩."""
    for k in keys:
        v = src
        for part in k.split('.'):
            v = v.get(part) if isinstance(v, dict) else None
        if v not in (None, '', []): return v
    return None

# 이미지 필드 후보. 못 찾으면 _source 안의 '그림 파일 주소처럼 생긴 문자열'을 자동으로 찾는다.
IMAGE_KEYS = ('img.small', 'img.medium', 'images.small', 'images.medium', 'image.small', 'image',
              'img', 'thumbnail', 'thumb', 'art.small', 'art', 'artwork', 'image_url', 'imageUrl',
              'previewImg.small', 'previewImg', 'preview')
IMG_RE = re.compile(r'\.(png|jpe?g|webp)(\?.*)?$', re.I)

def find_image(src):
    v = pick(src, *IMAGE_KEYS)
    if isinstance(v, dict):  # {small:…, big:…} 꼴이면 작은 것부터
        v = pick(v, 'small', 'thumbnail', 'medium', 'low', 'big', 'high', 'large', 'url')
    if isinstance(v, str) and IMG_RE.search(v):
        return urljoin(BASE, v)
    found = []
    def walk(x, path=''):
        if isinstance(x, dict):
            for k, y in x.items(): walk(y, path + '.' + k)
        elif isinstance(x, list):
            for y in x: walk(y, path)
        elif isinstance(x, str) and IMG_RE.search(x):
            found.append((('small' in path.lower() or 'thumb' in path.lower()) * -1, x))
    walk(src)
    return urljoin(BASE, sorted(found)[0][1]) if found else ''

def text(v):
    if v is None: return ''
    if isinstance(v, dict): v = pick(v, 'ko', 'ko-kr', 'en', 'en-us', 'name', 'text') or ''
    if isinstance(v, list): return ' · '.join(text(x) for x in v if text(x))
    v = re.sub(r'<[^>]+>', '', str(v)).replace('\\n', '\n')
    v = '\n'.join(re.sub(r'[ \t]+', ' ', x).strip() for x in html.unescape(v).split('\n'))
    return re.sub(r'\n{2,}', '\n', v).strip()

# 덱 빌더 API 는 진영·종류·등급을 숫자 코드로 준다 (2026-12 응답 기준으로 확인)
FACTIONS = {0: ('중립', 'Neutral'), 1: ('괴물', 'Monsters'), 2: ('닐프가드', 'Nilfgaard'),
            3: ('북부 왕국', 'Northern Realms'), 4: ('스코이아텔', "Scoia'tael"),
            5: ('스켈리게', 'Skellige'), 6: ('신디케이트', 'Syndicate')}
TYPES = {1: '리더', 2: '특수', 4: '유닛', 8: '유물', 16: '전략'}
GROUPS = {1: '브론즈', 2: '실버', 3: '골드'}
RARITY = {5: '일반', 15: '레어', 20: '에픽', 25: '전설'}

def card(row, leader=False, lang='ko'):
    s = row.get('_source', row)
    tr = (s.get('translations') or {}).get(lang) or {}
    f = s.get('faction')
    fk, fe = FACTIONS.get(f, (text(f), text(f))) if isinstance(f, int) else (text(f), text(f))
    t = s.get('type')
    img = s.get('preview_img_path') or s.get('ability_img_path')
    big = urljoin(BASE, img.get('big') or img.get('small')) if isinstance(img, dict) else ''
    img = urljoin(BASE, img.get('small') or img.get('big')) if isinstance(img, dict) else find_image(s)
    return {
        'id':         str(row.get('_id') or s.get('id') or ''),
        'name':       text(tr.get('name') or s.get('name')),
        'name_en':    text(s.get('name')),
        'faction':    fk,
        'faction_en': fe,
        'faction2':   ' · '.join(FACTIONS.get(x, ('', ''))[0] for x in (s.get('secondary_factions') or [])),
        'type':       '리더' if leader else TYPES.get(t, text(t)),
        'tier':       ' · '.join(x for x in (GROUPS.get(s.get('card_group'), ''), RARITY.get(s.get('rarity'), '')) if x),
        'power':      s.get('power'),
        'armor':      s.get('armour'),
        'provision':  s.get('provisions_cost'),
        'tags':       text(tr.get('categories')),
        'ability':    text(tr.get('tooltip')),
        'ability_raw': tr.get('tooltip') or '',
        'flavor':     text(tr.get('fluff')),
        'keywords':   s.get('keywords') or [],
        'set':        s.get('availability'),
        'img':        img,
        'img_big':    big or img,
    }

def load(kind, lang):
    p = os.path.join(HERE, 'raw_%s_%s.json' % (kind, lang))
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []

def merge():
    """한글 응답이 기본. 한글에 없는 카드만 영문 응답에서 채운다."""
    out = {}
    for kind in ('leaders', 'cards'):
        for lang in ('ko', 'en'):
            for r in load(kind, lang):
                c = card(r, kind == 'leaders', lang)
                if c['id'] not in out: out[c['id']] = c
    return list(out.values())

FACTION_ORDER = ['Northern Realms', 'Monsters', 'Nilfgaard', "Scoia'tael", 'Skellige', 'Syndicate', 'Neutral']

def esc(x): return html.escape('' if x is None else str(x))

THUMB_W = 96  # 표 썸네일 너비(px). 누르면 큰 그림이 뜬다

def thumb(c):
    if not c.get('img'): return ''
    return ('<img class="gw-card" src="%s" data-big="%s" alt="%s" loading="lazy" referrerpolicy="no-referrer" '
            'width="%d" style="width:%dpx;height:auto;border-radius:5px;cursor:zoom-in;display:block">'
            % (esc(c['img']), esc(c.get('img_big') or c['img']), esc(c['name']), THUMB_W, THUMB_W))

# 썸네일을 누르면 큰 카드 그림을 화면 가운데 띄우는 작은 뷰어 (Esc·바깥 클릭으로 닫기)
ZOOM = """<style>
#gw-zoom{position:fixed;inset:0;z-index:999;display:none;align-items:center;justify-content:center;
 background:rgba(0,0,0,.78);cursor:zoom-out;padding:16px}
#gw-zoom.on{display:flex}
#gw-zoom img{max-width:min(92vw,520px);max-height:92vh;border-radius:12px;box-shadow:0 10px 40px rgba(0,0,0,.6)}
#gw-zoom figcaption{position:absolute;bottom:14px;left:0;right:0;text-align:center;color:#eee;font-size:14px}
</style>
<figure id="gw-zoom"><img alt=""><figcaption></figcaption></figure>
<script>
document.addEventListener('click', function (e) {
  var z = document.getElementById('gw-zoom'); if (!z) return;
  var t = e.target;
  if (t.classList && t.classList.contains('gw-card')) {
    z.querySelector('img').src = t.getAttribute('data-big') || t.src;
    z.querySelector('figcaption').textContent = t.alt;
    z.classList.add('on'); e.preventDefault();
  } else if (z.classList.contains('on') && z.contains(t)) { z.classList.remove('on'); }
});
document.addEventListener('keydown', function (e) {
  if (e.key === 'Escape') { var z = document.getElementById('gw-zoom'); if (z) z.classList.remove('on'); }
});
</script>
"""

def rich(raw):
    """<keyword=x>배치</keyword>: … → 키워드 칩. 줄 첫머리의 '키워드:' 는 진한 라벨로."""
    raw = str(raw).replace('\\n', '\n')
    out = []
    for line in raw.split('\n'):
        line = line.strip()
        if not line: continue
        parts = re.split(r'(<keyword=\w+>.*?</keyword>)', line)
        h = ''
        for x in parts:
            m = re.match(r'<keyword=(\w+)>(.*?)</keyword>', x)
            if m:
                h += '<span class="kw" data-k="%s">%s</span>' % (m.group(1), esc(html.unescape(re.sub('<[^>]+>', '', m.group(2)))))
            else:
                h += esc(html.unescape(re.sub(r'<[^>]+>', '', x)))
        # 키워드 바로 뒤 콜론(배치: / 명령: / 배치 (근접):) = 발동 조건 → 라벨
        h = re.sub(r'((?:<span class="kw"[^>]*>[^<]*</span>)(?:\s*\([^)]*\))?)\s*:', r'<span class="lead">\1</span>', h)
        out.append('<p>%s</p>' % h)
    return ''.join(out)

TIER_CLS = {'골드': 'gold', '브론즈': 'bronze', '실버': 'silver'}

def stats(c):
    g = c['tier'].split(' · ')
    tier = '<span class="tier %s">%s</span>' % (TIER_CLS.get(g[0], 'gold' if c['type'] == '리더' else ''), esc(c['tier']))
    nums = []
    if c['type'] == '유닛':
        nums.append('<span class="num pw" title="전투력">⚔ %s</span>' % esc(c['power']))
    if c.get('armor'):
        nums.append('<span class="num ar" title="방어구">🛡 %s</span>' % esc(c['armor']))
    if c.get('provision') not in (None, 0):
        nums.append('<span class="num pv" title="%s">%s %s</span>' % (
            '리더 추가 보급' if c['type'] == '리더' else '보급 비용', '＋' if c['type'] == '리더' else '◆', esc(c['provision'])))
    return '<div class="gw-st"><span class="ty">%s</span>%s<div>%s</div></div>' % (esc(c['type']), tier, ''.join(nums))

def namecell(c):
    tags = ''.join('<span class="tag">%s</span>' % esc(t) for t in c['tags'].split(' · ') if t)
    sub = '<div class="en">%s</div>' % esc(c['name_en']) if c['name_en'] and c['name_en'] != c['name'] else ''
    f2 = '<div class="f2">＋%s</div>' % esc(c['faction2']) if c.get('faction2') else ''
    return '<div class="gw-nm"><b>%s</b>%s%s<div class="tags">%s</div></div>' % (esc(c['name']), sub, f2, tags)

def effcell(c):
    fl = '<p class="fl">%s</p>' % esc(c['flavor']) if c.get('flavor') else ''
    return '<div class="gw-ef">%s%s</div>' % (rich(c.get('ability_raw') or c['ability']), fl)

STYLE = """<style>
/* 카드 표만 본문 폭(940px)을 넘어 창 너비까지 넓힌다. 글은 그대로 */
.main{container-type:inline-size}
.gw-wide{width:calc(100cqw - 56px);max-width:none}
@media (max-width:860px){.gw-wide{width:auto}}
.gw-tbl td{vertical-align:top}
.gw-tbl td.ic{width:1%}
.gw-nm{min-width:150px;max-width:210px}
.gw-nm b{font-size:15px;line-height:1.35;display:block}
.gw-nm .en{font-size:12px;opacity:.6;margin-top:2px;line-height:1.3}
.gw-nm .f2{font-size:12px;color:var(--acc2);margin-top:2px}
.gw-nm .tags{margin-top:6px;display:flex;flex-wrap:wrap;gap:3px}
.gw-nm .tag{font-size:11px;padding:1px 6px;border-radius:9px;background:var(--surf2);border:1px solid var(--line);white-space:nowrap}
.gw-st{min-width:84px;font-size:12.5px;line-height:1.5;white-space:nowrap}
.gw-st .ty{display:block;opacity:.7}
.gw-st .tier{display:inline-block;font-size:11px;padding:0 6px;border-radius:4px;margin:2px 0 6px}
.gw-st .tier.gold{background:var(--acc2-soft);color:var(--acc2);font-weight:600}
.gw-st .tier.bronze{background:var(--surf2);border:1px solid var(--line)}
.gw-st .num{display:block;font-variant-numeric:tabular-nums;font-weight:600}
.gw-st .num.pv{color:var(--acc)}
.gw-tbl{width:100%}
.gw-tbl td.gw-efc{width:100%}
.gw-ef{min-width:300px;font-size:14px;line-height:1.6}
.gw-ef p{margin:0 0 5px}
.gw-ef p.fl{margin-top:8px;font-size:12px;line-height:1.55;font-style:italic;opacity:.55}
.gw-ef .kw{color:var(--acc);font-weight:600}
.gw-ef .lead{display:inline-block;background:var(--acc-soft);border-radius:4px;padding:0 6px;margin-right:4px;font-weight:600}
.gw-ef .lead .kw{color:var(--acc)}
</style>
"""

def section(cards, date):
    groups = {}
    for c in cards: groups.setdefault(c['faction_en'] or c['faction'] or '기타', []).append(c)
    order = [f for f in FACTION_ORDER if f in groups] + sorted(f for f in groups if f not in FACTION_ORDER)
    # 첫 열 머리글이 비어 있으면 BG3 cardify 처럼 모바일에서 아이콘 칸(ic)으로 취급된다
    head = ('<div class="tw gw-wide"><table class="gw-tbl"><thead><tr><th></th><th>카드</th><th>정보</th><th>효과</th></tr></thead>'
            '<tbody>%s</tbody></table></div>')
    parts = ['## 🃏 카드 목록 (%s)\n' % date, NOTICE, ZOOM + STYLE,
             '공식 덱 빌더 데이터로 만든 전체 카드 목록이에요(Gwentfinity 패치 반영, 총 %d장). '
             '진영별로 접혀 있고, 리더 → 보급 비용 높은 순. 카드 그림을 누르면 크게 보여요. 페이지 검색(Ctrl+F)으로 키워드를 찾으면 돼요. '
             '갱신은 `src/gwent/tools/make_cards.py`.\n' % len(cards)]
    for f in order:
        cs = sorted(groups[f], key=lambda c: (c['type'] != '리더', -(c['provision'] or 0), c['name']))
        rows = ''.join('<tr><td class="ic">%s</td><td>%s</td><td>%s</td><td class="gw-efc">%s</td></tr>' % (
            thumb(c), namecell(c), stats(c), effcell(c)) for c in cs)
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
    missing = [k for k in ('name', 'faction', 'provision', 'ability', 'img') if not any(c.get(k) for c in cards)]
    if missing: print('⚠️ 비어 있는 필드:', ', '.join(missing), '— pick()/IMAGE_KEYS 후보에 실제 필드명을 추가하세요')
    n_img = sum(1 for c in cards if c.get('img'))
    splice(section(cards, datetime.date.today().isoformat()))
    print('cards.json %d장(이미지 %d장) → guide.md 카드 목록 섹션 갱신' % (len(cards), n_img))

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if cmd in ('fetch', 'all'): fetch()
    if cmd in ('build', 'all'): build()
