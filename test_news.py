import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import news


class NewsTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 1, 3, tzinfo=news.KST)
        self.raw = dict(title='OpenAI releases Codex 1.0 for developers', category='dev',
                        published='2025-12-31T15:01:00Z', url='https://example.org/a?utm_medium=abc#top', source='Test')

    def item(self, **kwargs):
        return news.story(self.raw | kwargs, self.now)

    def test_kst_shards_and_repeat(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(news, 'ARCHIVE', Path(folder)):
            item = self.item()
            self.assertEqual(news.shard(item), Path(folder, '2026/01/01/00.json'))
            self.assertEqual(news.merge([item, item]), 1)
            self.assertEqual(news.merge([item]), 0)
            self.assertEqual(list(news.archive()), [item])

    def test_identity_and_versions(self):
        index = news.Index()
        self.assertTrue(index.add(self.item()))
        self.assertFalse(index.add(self.item(title='다른 제목 사용',url='http://www.example.org/a/')))
        self.assertFalse(index.add(self.item(title='[뉴스] OpenAI releases Codex 1.0 for developers!',url='https://example.com/b')))
        self.assertTrue(index.add(self.item(title='OpenAI releases Codex 2.0 for developers',url='https://example.com/c')))

    def test_syndication(self):
        index = news.Index()
        self.assertTrue(index.add(self.item(title='기술직 채용 29% 감소, AI 코딩 도입 영향')))
        self.assertFalse(index.add(self.item(title='AI 코딩 쓰는 기업, 기술직 채용 29% 줄었다',url='https://example.com/b')))

    def test_shared_inbox(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(news, 'ARCHIVE', Path(folder)):
            guide = self.raw | dict(title='How to use Codex 1.0 for developers')
            batch = [None, {}, self.raw, guide, guide | dict(url='https://example.org/b')]
            news.save(Path(folder, 'batch.json'), batch)
            with patch('builtins.print') as warn:
                rows = list(news.inbox(self.now, Path(folder)))
            self.assertEqual(warn.call_count, 2)
            self.assertEqual(len(rows), 2)
            self.assertEqual(news.merge(rows + [self.item()]), 1)
            self.assertEqual(news.merge(rows), 0)

    def test_validate(self):
        for bad in [dict(url='javascript:alert(1)'), dict(category='sport'), dict(published='2027-02-01T12:00:00Z'),
                    dict(published='2025-12-01'), dict(tags='invalid')]:
            with self.assertRaises(ValueError):
                self.item(**bad)

    def test_rss_and_atom(self):
        data = """<rss><channel><item><title>How to build AI game characters</title>
          <link>https://example.com</link><pubDate>Tue, 30 Dec 2025 12:00:00 GMT</pubDate>
          </item><item><title>AI game engine released</title><pubDate>today</pubDate><link>x</link></item>
          <item><title>Webinar: how to build games with AI</title><pubDate>today</pubDate><link>x</link></item>
          <item><title>How to build a game</title><pubDate>today</pubDate><link>x</link></item>
          </channel></rss>"""
        rows = list(news.parse_feed(data.encode(), 'search', None))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['category'], 'game')
        self.assertEqual(rows[0]['title'], 'How to build AI game characters')
        atom = b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>AI coding guide</title><link rel="self" href="https://example.com/feed"/><link href="https://example.com/"/><updated>2025-12-31T15:00:00Z</updated></entry></feed>'
        entry = next(news.parse_feed(atom,'Test',None))
        self.assertEqual(entry['category'], 'dev')
        self.assertEqual(entry['url'], 'https://example.com/')

    def test_guide_content(self):
        guides = list(news.guides())
        self.assertEqual({g['category'] for g in guides}, set(news.CATEGORIES))
        for g in guides:
            self.assertGreaterEqual(len(g['steps']), 2)
            self.assertTrue(all('|' in step for step in g['steps']))
            self.assertTrue(g['url'].startswith('https://'))
            self.assertGreater(len(g['prompt']), 60)

    def test_guide_references_and_deduplication(self):
        original = news.read_json(next(Path('guides').glob('*.json')))[0]
        record = original | dict(references=[dict(source='Example', url='https://example.org/guide')])
        def load(batch):
            with patch.object(Path, 'glob', return_value=[Path('batch.json')]), patch.object(news, 'read_json', return_value=batch):
                return list(news.guides())
        self.assertEqual(load([record])[0]['references'], record['references'])
        utc = record | dict(published='2026-12-24T15:01:00Z')
        self.assertEqual(load([utc])[0]['published'], '2026-12-25T00:01:00+09:00')
        with self.assertRaises(ValueError):
            load([record | dict(references=[dict(source='Bad', url='javascript:alert(1)')])])
        with self.assertRaises(ValueError):
            load([record, record | dict(id='another-guide', title='A different title')])
        with self.assertRaises(ValueError):
            load([record, record | dict(id='another-guide', prompt='Other prompt')])

    def test_tag_fields(self):
        for entry in news.read_json(Path('annotations.json')).values():
            self.assertTrue(news.tag_fields(entry)['facets']['tasks'])
        entry = dict(title='Example', tasks=['테스트'], tools=['Codex'], tags=['경계값'])
        self.assertEqual(news.tag_fields(entry)['tags'], ['테스트','Codex','경계값'])
        self.assertEqual(news.tag_fields(entry | dict(tools=[]))['tags'], ['테스트','경계값'])
        for bad in [dict(tasks=[]), dict(tools='Codex'), dict(tags=['codex']), dict(tags=[' '])]:
            with self.assertRaises(ValueError):
                news.tag_fields(entry | bad)

    def test_record_types(self):
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder, 'archive')
            rows = [self.item(), self.item(url='https://example.org/old', title='Past news')]
            del rows[1]['kind']
            with patch.object(news, 'ARCHIVE', archive):
                news.merge(rows)
                self.assertEqual(len(list(news.archive())), 2)
                self.assertEqual(len([x for x in news.archive() if x.get('kind')=='resource']), 1)
