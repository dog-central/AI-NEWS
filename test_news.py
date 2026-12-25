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
            batch = [None, {}, self.raw, self.raw | dict(url='https://example.org/b')]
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
        data = """<rss><channel><item><title>게임 AI 캐릭터 도입 - 매체</title><source>매체</source>
          <link>https://example.com</link><pubDate>Tue, 30 Dec 2025 12:00:00 GMT</pubDate>
          </item><item><title>치킨 게임 AI 경쟁</title><pubDate>today</pubDate><link>x</link></item>
          </channel></rss>"""
        rows = list(news.parse_feed(data.encode(), 'search', None))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['category'], 'game')
        self.assertEqual(rows[0]['title'], '게임 AI 캐릭터 도입')
        atom = b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>AI coding</title><link href="https://example.com/"/><updated>2025-12-31T15:00:00Z</updated></entry></feed>'
        self.assertEqual(next(news.parse_feed(atom,'Test',None))['category'], 'dev')
