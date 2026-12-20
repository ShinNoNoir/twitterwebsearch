import json
import unittest
from unittest import mock

import requests

from twitterwebsearch.errors import TwitterWebSearchError
from twitterwebsearch.searcher import download_tweets, find_value


class FakeResponse:
    def __init__(self, text, status_code=200, url='https://twitter.com/test'):
        self.text = text
        self.status_code = status_code
        self.url = url


INITIAL_HTML = '<span data-max-position="max1"></span><span data-min-position="p1"></span>'

TWEET_HTML_1 = (
    '<div class="tweet" data-tweet-id="1001" data-permalink-path="/alice/status/1001" '
    'data-screen-name="alice" data-name="Alice" data-user-id="42">'
    '<div class="content"><p class="tweet-text" lang="en">First</p></div></div>'
)

TWEET_HTML_2 = (
    '<div class="tweet" data-tweet-id="1003" data-permalink-path="/bob/status/1003" '
    'data-screen-name="bob" data-name="Bob" data-user-id="43">'
    '<div class="content"><p class="tweet-text" lang="en">Second</p></div></div>'
)


class SearcherTests(unittest.TestCase):
    def test_find_value(self):
        html = '<div data-min-position="12345"></div>'
        self.assertEqual(find_value(html, 'data-min-position'), '12345')

    def test_find_value_missing_key_returns_empty_string(self):
        self.assertEqual(find_value('<div></div>', 'data-min-position'), '')
        self.assertEqual(find_value('<div data-min-position="abc', 'data-min-position'), '')

    @mock.patch('twitterwebsearch.searcher.requests.get')
    def test_download_tweets_paginates_and_quotes_query(self, mock_get):
        responses = [
            FakeResponse(INITIAL_HTML),
            FakeResponse(json.dumps({
                'min_position': 'p2',
                'has_more_items': True,
                'items_html': TWEET_HTML_1,
            })),
            FakeResponse(json.dumps({
                'min_position': 'p2',
                'has_more_items': True,
                'items_html': TWEET_HTML_2,
            })),
        ]
        mock_get.side_effect = responses

        tweets = list(download_tweets(search='python tips', sleep=0))

        self.assertEqual([t['tweet_id'] for t in tweets], ['1001', '1003'])
        self.assertEqual(mock_get.call_count, 3)
        first_url = mock_get.call_args_list[0][0][0]
        self.assertIn('q=python+tips', first_url)
        second_url = mock_get.call_args_list[1][0][0]
        self.assertIn('q=python+tips', second_url)
        self.assertIn('max_position=p1', second_url)
        third_url = mock_get.call_args_list[2][0][0]
        self.assertIn('max_position=p2', third_url)

    @mock.patch('twitterwebsearch.searcher.requests.get')
    def test_download_tweets_raises_clear_error_on_html_response(self, mock_get):
        mock_get.side_effect = [
            FakeResponse(INITIAL_HTML),
            FakeResponse('<!DOCTYPE html><html><body>Login required</body></html>'),
        ]

        with self.assertRaises(TwitterWebSearchError) as ctx:
            list(download_tweets(search='python', sleep=0))

        message = str(ctx.exception)
        self.assertIn('did not return JSON', message)
        self.assertIn('Login required', message)

    @mock.patch('twitterwebsearch.searcher.requests.get')
    def test_download_tweets_raises_on_http_error(self, mock_get):
        mock_get.return_value = FakeResponse('Forbidden', status_code=403)

        with self.assertRaises(TwitterWebSearchError) as ctx:
            list(download_tweets(search='python', sleep=0))

        self.assertIn('HTTP 403', str(ctx.exception))

    @mock.patch('twitterwebsearch.searcher.requests.get')
    def test_download_tweets_raises_on_connection_error(self, mock_get):
        mock_get.side_effect = requests.ConnectionError('network down')

        with self.assertRaises(TwitterWebSearchError) as ctx:
            list(download_tweets(search='python', sleep=0))

        self.assertIn('Could not reach Twitter', str(ctx.exception))

    @mock.patch('twitterwebsearch.searcher.requests.get')
    def test_download_tweets_rejects_payload_without_items_html(self, mock_get):
        mock_get.side_effect = [
            FakeResponse(INITIAL_HTML),
            FakeResponse(json.dumps({'min_position': 'p2'})),
        ]

        with self.assertRaises(TwitterWebSearchError) as ctx:
            list(download_tweets(search='python', sleep=0))

        self.assertIn('items_html', str(ctx.exception))

    @mock.patch('twitterwebsearch.searcher.requests.get')
    def test_profile_mode_stops_when_has_more_items_is_false(self, mock_get):
        profile_html = '<span data-max-position="max1"></span><span data-min-position="p1"></span>'
        mock_get.side_effect = [
            FakeResponse(profile_html),
            FakeResponse(json.dumps({
                'min_position': 'p2',
                'has_more_items': False,
                'items_html': TWEET_HTML_1,
            })),
        ]

        tweets = list(download_tweets(profile='alice', sleep=0))

        self.assertEqual([t['tweet_id'] for t in tweets], ['1001'])
        self.assertEqual(mock_get.call_count, 2)
        self.assertIn('/i/profiles/show/alice/timeline', mock_get.call_args_list[1][0][0])


if __name__ == '__main__':
    unittest.main()
