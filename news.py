"""Collect practical references and publish AI guides. Python 3.11+."""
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
AI = (r'\bAI\b|artificial intelligence|generative|GPT|LLM|claude|codex|copilot|gemini|cursor|'
      r'\bagents?\b|agentic|prompt|machine learning|rag pipeline|kiro|amazon bedrock|fine.tun|'
      r'neural rendering|inference|nemotron|pytorch|gemma|junie|transformers|diffusion model')
GAME = r'\bgames?\b|gameplay|gaming|game dev|unreal engine|roblox|\bnpc|unity engine|playtesting'
METHOD = (r'\bhow (to|we|i)\b|tutorial|walkthrough|step.by.step|best practices|tips for|skills .* use|'
          r'lessons learned|\bguide\b|quickstart|checklist|hands.on|field notes|self.hosting|'
          r'\b(build|building|modernizing|debugging|integrating|optimizing|evaluating|orchestrating|'
          r'tune|tuning|fine.tune|fine.tuning|prototyping|using|playtesting|migrating|customize)\b')
SKIP = (r'announcing|introducing|what.s new|webinar|conference|bootcamp|sponsored|training course|'
        r'certification|livestream|partnership|raising|funding|\blaunches\b|new features|availability report')
RULES = {
    '프롬프트': 'prompt', '코드 리뷰': 'review', '평가': r'eval|benchmark|test',
    '플레이테스트': 'playtest', '프로토타입': 'prototyp|playable',
    '게임 제작': r'\bgames?\b|game dev|gameplay|unreal engine|unity engine|playtest',
    'Copilot': 'copilot', 'Codex': 'codex', 'Gemini': 'gemini', 'Claude': 'claude',
    '에이전트': 'agent', '검색': r'search|\bRAG\b', '모델 학습': 'fine.tun|training|pytorch',
    '최적화': 'optim|latency|faster|inference', '자동화': 'automation|workflow',
    '음성': 'voice|audio|transcription', 'API': r'API|SDK|MCP',
}

FEEDS = [
    ('OpenAI Developers', 'https://developers.openai.com/rss.xml', 'dev'),
    ('OpenAI', 'https://openai.com/news/rss.xml', 'game'),
    ('AWS for Games', 'https://aws.amazon.com/blogs/gametech/feed/', 'game'),
    ('Game Developer', 'https://www.gamedeveloper.com/rss.xml', 'game'),
    ('GitHub Blog', 'https://github.blog/feed/', 'dev'),
    ('Simon Willison', 'https://simonwillison.net/atom/everything/', 'dev'),
    ('JetBrains', 'https://blog.jetbrains.com/ai/feed/', 'dev'),
    ('VS Code', 'https://code.visualstudio.com/feed.xml', 'dev'),
    ('NVIDIA', 'https://developer.nvidia.com/blog/feed/', 'dev'),
    ('Hugging Face', 'https://huggingface.co/blog/feed.xml', 'dev'),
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
        publisher = source
        title = title.removesuffix(' - ' + publisher).strip()
        link = next((l for l in node.findall('link') if l.get('rel', 'alternate') == 'alternate'), None)
        if link is None:
            continue
        url = link.get('href') or link.text or ''
        date = node.findtext('pubDate') or node.findtext('published') or node.findtext('updated')
        if not date or re.search(SKIP, title, re.I):
            continue
        if source in ('NVIDIA', 'Hugging Face') and not re.search(
                r'\bagents?\b|coding|code |prompt|game|3D generation|structured output|tool.calling',title,re.I):
            continue
        if re.search(r'robot|physical ai|supply chain|(?:AI )?factor(?:y|ies)|protein|biomed|healthcare',title,re.I):
            continue
        game = bool(re.search(GAME, title, re.I))
        # OpenAI's broad feed is only for game projects. Its developer feed covers coding.
        if source == 'OpenAI':
            if not game or not re.search(r'game development|prototyping games|build.*game', title, re.I):
                continue
        else:
            if not re.search(METHOD, title, re.I):
                continue
            if source != 'OpenAI Developers' and not re.search(AI, title, re.I):
                continue
        section = 'game' if game or category == 'game' else 'dev'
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
    return dict(id=key, kind='resource', category=category, title=title, url=url, source=source,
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
    overlap = (words & terms) - {'말로','만든다','최대'}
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
                item = story(raw, now)
                if raw.get('kind') == 'resource' or re.search(METHOD, item['title'], re.I):
                    yield item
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
        # Limit backfill per publisher while retaining evergreen tutorials.
        valid = []
        for raw in batch or []:
            try:
                item = story(raw, now)
            except (TypeError, ValueError, OverflowError):
                continue
            if datetime.fromisoformat(item['published']) >= now - timedelta(days=365):
                valid.append(item)
        candidates.extend(sorted(valid, key=lambda i: i['published'], reverse=True)[:15])
    print('New resources:', merge(candidates))


def tag_fields(entry):
    facets = {key: entry[key] for key in ('tasks', 'tools', 'tags')}
    labels = []
    for key, values in facets.items():
        if (not isinstance(values, list) or (not values and key != 'tools')
                or not all(isinstance(v, str) and 0 < len(v) <= 24 and v == v.strip() for v in values)):
            raise ValueError(f'Invalid {key} in {entry["title"]}')
        labels.extend(values)
    if len({v.casefold() for v in labels}) != len(labels):
        raise ValueError(f'Duplicate tags in {entry["title"]}')
    # Keep flat tags for search, RSS and clients that predate the grouped filters.
    return dict(facets=facets, tags=labels)


def guides():
    seen = set()
    titles, prompts = set(), set()
    for path in sorted(Path('guides').glob('*.json')):
        for row in read_json(path):
            if not re.fullmatch(r'[a-z0-9-]+', row['id']) or row['id'] in seen:
                raise ValueError(f'Invalid or duplicate guide ID in {path}')
            seen.add(row['id'])
            published = datetime.fromisoformat(row['published'])
            if row['category'] not in CATEGORIES or not published.tzinfo:
                raise ValueError(f'Invalid category or date in {path}')
            row = dict(row, published=published.astimezone(KST).isoformat(timespec='seconds'))
            for k in ('title','intro','prompt','sample','check','source'):
                if not isinstance(row[k], str) or not row[k].strip():
                    raise ValueError(f'Missing {k} in {path}')
            if not isinstance(row['steps'], list) or not row['steps'] or not all(isinstance(v,str) and v.strip() for v in row['steps']):
                raise ValueError(f'Invalid steps in {path}')
            row.update(tag_fields(row))
            del row['tasks'], row['tools']
            title = signature(row)
            prompt = clean(row['prompt']).casefold()
            if title in titles or prompt in prompts:
                raise ValueError(f'Duplicate guide title or prompt in {path}')
            titles.add(title)
            prompts.add(prompt)
            refs = []
            for ref in row.get('references', []):
                if not isinstance(ref['source'], str) or not ref['source'].strip():
                    raise ValueError(f'Missing reference name in {path}')
                refs.append(dict(source=ref['source'], url=normalize_url(ref['url'])))
            yield dict(row, kind='guide', url=normalize_url(row['url']), references=refs)


def build():
    out = Path('public')
    shutil.copytree('site', out, dirs_exist_ok=True)
    notes = sorted(guides(), key=lambda x: datetime.fromisoformat(x['published']), reverse=True)
    save(out / 'guides.json', notes)
    items = sorted((x for x in archive() if x.get('kind') == 'resource'),
                   key=lambda x: x['published'], reverse=True)
    annotations = read_json(Path('annotations.json'))
    for item in items:
        if entry := annotations.get(item['id']):
            item['original'] = item['title']
            item['title'] = entry['title']
            item['tip'] = entry['tip']
            item.update(tag_fields(entry))
    days = defaultdict(list)
    for item in items:
        days[item['published'][:10]].append(item)
    for day, rows in days.items():
        save(out / 'resources' / (day + '.json'), rows)
    save(out / 'index.json', dict(updated=datetime.now(KST).isoformat(timespec='minutes'),
                                  categories=CATEGORIES, days={d: len(rows) for d, rows in days.items()}))
    save(out / 'recent.json', items[:100])
    save(out / 'library.json', items)
    rss = ET.Element('rss', version='2.0')
    channel = ET.SubElement(rss, 'channel')
    ET.SubElement(channel, 'title').text = 'AI 활용 노트 · 게임과 개발'
    ET.SubElement(channel, 'link').text = BASE
    ET.SubElement(channel, 'description').text = 'AI 활용 가이드와 실전 참고 자료'
    for item in sorted(notes + items, key=lambda x: x['published'], reverse=True)[:50]:
        row = ET.SubElement(channel, 'item')
        ET.SubElement(row, 'title').text = item['title']
        is_guide = item['kind'] == 'guide'
        ET.SubElement(row, 'link').text = BASE+'#guide/'+item['id'] if is_guide else item['url']
        ET.SubElement(row, 'description').text = item['intro'] if is_guide else item['source']
        ET.SubElement(row, 'guid', isPermaLink='false').text = item['id']
        ET.SubElement(row, 'pubDate').text = format_datetime(datetime.fromisoformat(item['published']))
        for tag in [CATEGORIES[item['category']], *item['tags']]:
            ET.SubElement(row, 'category').text = tag
    ET.ElementTree(rss).write(out / 'feed.xml', encoding='utf-8', xml_declaration=True)
    print(f'{len(notes)} guides, {len(items)} resources, {len(days)} days')


if __name__ == '__main__':
    {'collect': collect, 'build': build}[sys.argv[1]]()
