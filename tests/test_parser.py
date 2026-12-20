import unittest
from pathlib import Path

from twitterwebsearch.parser import has_class, parse_search_results, parse_tweet_tag

FIXTURES = Path(__file__).resolve().parent / 'fixtures'


class ParserTests(unittest.TestCase):
    def test_has_class(self):
        matcher = has_class('tweet')
        self.assertTrue(matcher('tweet active'))
        self.assertTrue(matcher('active tweet'))
        self.assertFalse(matcher('tweets'))
        self.assertFalse(matcher(''))
        self.assertFalse(matcher(None))

    def test_parse_search_results_skips_censored_tweets(self):
        html = (FIXTURES / 'search_results.html').read_text(encoding='utf-8')
        tweets = list(parse_search_results(html))
        self.assertEqual([t['tweet_id'] for t in tweets], ['1001', '1003'])

    def test_parse_tweet_fields(self):
        html = (FIXTURES / 'search_results.html').read_text(encoding='utf-8')
        first = next(parse_search_results(html))
        self.assertEqual(first['tweet_id'], '1001')
        self.assertEqual(first['permalink'], '/alice/status/1001')
        self.assertEqual(first['screen_name'], 'alice')
        self.assertEqual(first['name'], 'Alice')
        self.assertEqual(first['user_id'], '42')
        self.assertEqual(first['lang'], 'en')
        self.assertEqual(first['tweet_text'], 'Hello @bob check link \U0001F600')
        self.assertEqual(first['urls'], ['https://example.com/post'])
        self.assertEqual(first['mentions'], ['@bob'])
        self.assertEqual(first['retweet_count'], 7)
        self.assertEqual(first['favorite_count'], 12)
        self.assertEqual(first['timestamp'], 1500000000.0)

    def test_parse_tweet_without_stats_or_timestamp(self):
        html = (FIXTURES / 'search_results.html').read_text(encoding='utf-8')
        second = list(parse_search_results(html))[1]
        self.assertEqual(second['tweet_id'], '1003')
        self.assertEqual(second['retweet_count'], 0)
        self.assertEqual(second['favorite_count'], 0)
        self.assertIsNone(second['timestamp'])
        self.assertEqual(second['urls'], [])
        self.assertEqual(second['mentions'], [])

    def test_parse_search_results_accepts_bytes(self):
        html = (
            '<div class="tweet" data-tweet-id="1" data-permalink-path="/a/1" '
            'data-screen-name="a" data-name="A" data-user-id="1">'
            '<div class="content"><p class="tweet-text" lang="en">Hi</p></div></div>'
        ).encode('utf-8')
        tweets = list(parse_search_results(html))
        self.assertEqual(len(tweets), 1)
        self.assertEqual(tweets[0]['tweet_text'], 'Hi')

    def test_parse_tweet_tag_without_content_returns_none(self):
        from bs4 import BeautifulSoup
        tag = BeautifulSoup(
            '<div class="tweet" data-tweet-id="1"></div>', 'html.parser'
        ).div
        self.assertIsNone(parse_tweet_tag(tag))


if __name__ == '__main__':
    unittest.main()
