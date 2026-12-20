import json
import tempfile
import unittest
from pathlib import Path

from twitterwebsearch import io

FIXTURES = Path(__file__).resolve().parent / 'fixtures'

SAMPLE_TWEETS = [
    {'tweet_id': '1', 'tweet_text': 'hello'},
    {'tweet_id': '2', 'tweet_text': 'world'},
]


class IoTests(unittest.TestCase):
    def test_save_and_load_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'tweets.ljson'
            io.save_tweets(SAMPLE_TWEETS, path)
            lines = path.read_text(encoding='utf-8').splitlines()
            self.assertEqual(len(lines), 2)
            self.assertEqual(json.loads(lines[0])['tweet_id'], '1')
            self.assertEqual(list(io.load_tweets(path)), SAMPLE_TWEETS)

    def test_load_tweets_skips_blank_lines(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'tweets.ljson'
            path.write_text('{"tweet_id": "1"}\n\n{"tweet_id": "2"}\n', encoding='utf-8')
            self.assertEqual(
                [t['tweet_id'] for t in io.load_tweets(path)], ['1', '2']
            )

    def test_read_search_results_from_html_file(self):
        tweets = list(io.read_search_results(FIXTURES / 'search_results.html'))
        self.assertEqual([t['tweet_id'] for t in tweets], ['1001', '1003'])


if __name__ == '__main__':
    unittest.main()
