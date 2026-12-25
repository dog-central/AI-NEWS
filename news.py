"""Collect AI news and build a static archive. Python 3.11+, standard library."""
import hashlib
import html
import json
import re
import shutil
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime, parsedate_to_datetime
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from urllib.request import Request, urlopen

KST = timezone(timedelta(hours=9))
BASE = 'https://dog-central.github.io/AI-NEWS/'
ARCHIVE = Path('archive')
CATEGORIES = {'game': '게임', 'dev': '개발'}
AI = r'(?<![a-z])ai(?![a-z])|인공지능|생성형|gpt|codex|코덱스|copilot|코파일럿|클로드|claude|gemini|제미나이|LLM|딥러닝|머신러닝|cursor|커서 AI|anthropic|앤트로픽'
GAME = r'게임|게이머|게이밍|넥슨|엔씨소프트|크래프톤|넷마블|스팀|로블록스|언리얼|유니티|NPC|\bgam(e|ing)|unreal engine|roblox'
DEV = r'개발자|소프트웨어|프로그래밍|프로그램 개발|앱 개발|웹 개발|코딩|코드|오픈소스|깃허브|에이전트|코덱스|개발 도구|터미널|SDK|API|MCP|IDE\b|coding|coder|github|copilot|cursor|claude code|codex|developer|agentic|agent sdk|cli\b|vscode'
RULES = {
    'Claude': r'클로드|claude|앤트로픽|anthropic',
    'OpenAI': r'오픈AI|오픈에이아이|openai|gpt|codex|코덱스',
    'Gemini': r'gemini|제미나이',
    'Copilot': r'copilot|코파일럿',
    'GitHub': r'깃허브|github',
    '크래프톤': '크래프톤|krafton',
    '넥슨': '넥슨|nexon',
    'NVIDIA': '엔비디아|nvidia|DLSS',
    '게임 개발': '게임 개발|게임 제작|게임 만들|게임 디자인|게임 엔진|게임개발|유니티|언리얼|game dev',
    'NPC': 'NPC|CPC|게임 캐릭터',
    '그래픽': '그래픽|렌더링|이미지|아트|일러스트|DLSS|3D',
    '에이전트': '에이전트|agent',
    'AI 코딩': '코딩|코드|coding|codex|코덱스|cursor|claude code|copilot',
    '오픈소스': '오픈소스|오픈 소스|open.source',
    '보안': '보안|취약|해킹|security',
    '생성형 AI': '생성형|생성 AI|생성AI|generative',
    'API': r'API|SDK|MCP',
    '자동화': '자동화|automation',
}


def search(query):
    return 'https://news.google.com/rss/search?' + urlencode({
        'q': query + ' when:30d', 'hl': 'ko', 'gl': 'KR', 'ceid': 'KR:ko'})


FEEDS = [
    ('게임메카', 'https://www.gamemeca.com/rss.php', 'game'),
    ('GitHub', 'https://github.blog/changelog/feed/', 'dev'),
    ('GeekNews', 'https://news.hada.io/rss/news', None),
    ('게임 검색', search('게임 AI'), None),
    ('코딩 검색', search('AI 코딩'), None),
    ('개발 도구 검색', search('AI 개발자 도구'), None),
]


def clean(value):
    return ' '.join(html.unescape(value).split())


def parse_feed(data, source, category):
    if b'<!DOCTYPE' in data.upper():
        raise ValueError('Unexpected document type')
    root = ET.fromstring(data)
    for node in root.iter():
        node.tag = node.tag.split('}')[-1]
    entries = root.findall('./channel/item') + root.findall('entry')
    if not entries:
        raise ValueError('No RSS or Atom entries')
    for node in entries:
        title = clean(node.findtext('title') or '')
        publisher = clean(node.findtext('source') or source)
        title = title.removesuffix(' - ' + publisher).strip()
        link = node.find('link')
        if link is None:
            continue
        url = link.get('href') or link.text or ''
        date = node.findtext('pubDate') or node.findtext('published') or node.findtext('updated')
        if not date or not re.search(AI, title, re.I):
            continue
        if re.search(r'아시안게임|올림픽|게임 ?체인저|무료 교육|수강생|참가자 모집|부트캠프 모집|주가 전망|치킨 ?게임|파워.? 게임|슈퍼AI코딩|의료 코딩|특강|코딩 블록', title):
            continue
        if category == 'game' or re.search(GAME, title, re.I):
            section = 'game'
        elif category == 'dev' or re.search(DEV, title, re.I):
            section = 'dev'
        else:
            continue
        yield dict(title=title, source=publisher, url=url, published=date, category=section)


def fetch(feed):
    name, url, category = feed
    try:
        request = Request(url, headers={'User-Agent': 'AI-News/1.0 (+' + BASE + ')'})
        with urlopen(request, timeout=20) as response:
            data = response.read(5_000_000)
        items = list(parse_feed(data, name, category))
        print(f'{name}: {len(items)}')
        return items
    except Exception as exc:
        print(f'::warning::Feed unavailable ({name}): {type(exc).__name__}')
        return None


def normalize_url(value):
    parts = urlsplit(value.strip())
    if parts.scheme not in ('https', 'http') or not parts.hostname or parts.username is not None:
        raise ValueError('Invalid news URL')
    if len(value) > 2048 or re.search(r'[\s\\]', value):
        raise ValueError('Malformed news URL')
    query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
             if not k.lower().startswith('utm_') and k.lower() not in ('fbclid', 'gclid', 'mc_cid')]
    return urlunsplit((parts.scheme, parts.netloc.lower(), parts.path, urlencode(query), ''))


def story(raw, now):
    url = normalize_url(raw['url'])
    title, source = clean(raw['title']), clean(raw['source'])
    category = raw['category']
    if category not in CATEGORIES or not 4 <= len(title) <= 240 or not 1 <= len(source) <= 64:
        raise ValueError('Invalid metadata')
    try:
        dt = datetime.fromisoformat(raw['published'])
    except ValueError:
        dt = parsedate_to_datetime(raw['published'])
    if not dt.tzinfo or dt > now or dt.year < 2000:
        raise ValueError('Invalid date')
    tags = raw.get('tags', [])
    if not isinstance(tags, list) or not all(isinstance(t, str) and 0 < len(t.strip()) <= 24 for t in tags):
        raise ValueError('Invalid tags')
    auto = [tag for tag, rule in RULES.items() if re.search(rule, title, re.I)]
    labels = list(dict.fromkeys([clean(t) for t in tags] + auto))[:4]
    key = hashlib.sha256(url.encode()).hexdigest()[:20]
    return dict(id=key, category=category, title=title, url=url, source=source,
                published=dt.astimezone(KST).isoformat(timespec='seconds'),
                tags=labels or ['게임 산업' if category == 'game' else '개발 도구'])


def signature(item):
    title = unicodedata.normalize('NFKC', item['title']).casefold()
    title = re.sub(r'^\[[^\]]{1,20}\]\s*', '', title)
    return re.sub(r'[\W_]', '', title)


def url_key(item):
    parts = urlsplit(item['url'])
    return (parts.netloc.removeprefix('www.'), parts.path.rstrip('/'), tuple(sorted(parse_qsl(parts.query))))


COMMON = set('ai 게임 개발 개발자 코딩 도구 코드 에이전트 공개 출시 발표 도입 활용 기술 지원 시대 사용 만든 생성형 제작 도구로 개발자들 기업 시장 서비스 개발사 제공 통해 기반 게임사 개발에 확대 가능 인공지능 모델 github copilot for and the with from new now'.split())


def features(item):
    title = re.sub(r'(\w):(\w)', r'\1\2', item['title'].casefold())
    words = set()
    for word in re.findall(r'[가-힣]+|[a-z]+|[0-9]+(?:\.[0-9]+)?%?', title):
        word = re.sub(r'(?<=..)(?:으로|으로는|부터|에서|까지|에|은|는|을|를|가|와|과|의|로|도|이|만|서)$', '', word)
        if len(word) >= 2 and word not in COMMON:
            words.add(word)
    title = signature(item)
    grams = {title[i:i+2] for i in range(len(title)-1)}
    return grams, words, item['category'], set(re.findall(r'\d+\.\d+', item['title']))


def similar(current, prior):
    grams, words, section, versions = current
    previous, terms, other, older = prior
    if section != other or (versions and older and versions.isdisjoint(older)):
        return False
    overlap = words & terms
    if len(grams) >= 10 and 2 * len(grams & previous) >= .59 * (len(grams) + len(previous)):
        return True
    # Shared names, quantities or phrases can survive a rewritten headline.
    weight = sum(2 if len(w) >= 4 or w.endswith('%') else 1 for w in overlap)
    return len(overlap) >= 2 and weight >= 3 and (len(overlap) >= 3 or
            any(w.endswith('%') for w in overlap) or weight >= 4)


class Index:
    def __init__(self):
        self.urls, self.titles = set(), set()
        self.days = defaultdict(list)

    def add(self, item, *, existing=False):
        key, title = url_key(item), signature(item)
        if not title or key in self.urls or title in self.titles:
            return False
        day = datetime.fromisoformat(item['published']).date().toordinal()
        signals = features(item)
        if not existing:
            for d in range(day - 3, day + 4):
                for other in self.days.get(d, ()):
                    if similar(signals, other):
                        return False
        self.days[day].append(signals)
        self.urls.add(key)
        self.titles.add(title)
        return True


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def shard(item):
    t = item['published']
    return ARCHIVE / t[:4] / t[5:7] / t[8:10] / (t[11:13] + '.json')


def archive():
    for path in sorted(ARCHIVE.glob('*/*/*/*.json')):
        for item in read_json(path):
            if shard(item) != path:
                raise ValueError(f'Wrong partition: {path}')
            yield item


def merge(items):
    index = Index()
    for old in archive():
        index.add(old, existing=True)
    additions = defaultdict(list)
    for item in items:
        if index.add(item):
            additions[shard(item)].append(item)
    for path, new in additions.items():
        existing = read_json(path) if path.exists() else []
        save(path, sorted(existing + new, key=lambda x: x['published'], reverse=True))
    return sum(map(len, additions.values()))


def inbox(now, directory=Path('inbox')):
    for path in sorted(directory.glob('*.json')):
        try:
            if path.stat().st_size > 150_000:
                raise ValueError('Batch too large')
            batch = read_json(path)
            if not isinstance(batch, list) or len(batch) > 20:
                raise ValueError('Expected at most 20 stories')
        except (ValueError, RecursionError):
            print(f'::warning::Invalid batch: {path.name!r}')
            continue
        for i, raw in enumerate(batch):
            try:
                yield story(raw, now)
            except (AttributeError, TypeError, KeyError, ValueError, OverflowError):
                print(f'::warning::Skipping invalid story {i+1} in {path.name!r}')


def collect():
    now = datetime.now(KST)
    candidates = list(inbox(now))
    with ThreadPoolExecutor(max_workers=5) as pool:
        batches = list(pool.map(fetch, FEEDS))
    if all(b is None for b in batches):
        if not candidates:
            raise RuntimeError('All feeds unavailable')
        print('::warning::All RSS feeds unavailable')
    for batch in batches:
        for raw in batch or []:
            try:
                item = story(raw, now)
            except (TypeError, ValueError, OverflowError):
                continue
            if datetime.fromisoformat(item['published']) >= now - timedelta(days=31):
                candidates.append(item)
    print('New stories:', merge(candidates))


def build():
    out = Path('public')
    shutil.copytree('site', out, dirs_exist_ok=True)
    items = sorted(archive(), key=lambda x: x['published'], reverse=True)
    days = defaultdict(list)
    for item in items:
        days[item['published'][:10]].append(item)
    for day, rows in days.items():
        save(out / 'data' / (day + '.json'), rows)
    save(out / 'index.json', dict(updated=datetime.now(KST).isoformat(timespec='minutes'),
                                  categories=CATEGORIES, days={d: len(rows) for d, rows in days.items()}))
    save(out / 'recent.json', items[:100])
    rss = ET.Element('rss', version='2.0')
    channel = ET.SubElement(rss, 'channel')
    ET.SubElement(channel, 'title').text = 'AI NEWS · 게임과 개발'
    ET.SubElement(channel, 'link').text = BASE
    ET.SubElement(channel, 'description').text = '게임과 개발 분야의 AI 소식'
    for item in items[:50]:
        row = ET.SubElement(channel, 'item')
        ET.SubElement(row, 'title').text = item['title'] + ' · ' + item['source']
        ET.SubElement(row, 'link').text = item['url']
        ET.SubElement(row, 'guid', isPermaLink='false').text = item['id']
        ET.SubElement(row, 'pubDate').text = format_datetime(datetime.fromisoformat(item['published']))
        for tag in [CATEGORIES[item['category']], *item['tags']]:
            ET.SubElement(row, 'category').text = tag
    ET.ElementTree(rss).write(out / 'feed.xml', encoding='utf-8', xml_declaration=True)
    print(f'{len(items)} stories, {len(days)} days')


if __name__ == '__main__':
    {'collect': collect, 'build': build}[sys.argv[1]]()
