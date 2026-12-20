"""
Module for using the web interface of Twitter's search.
"""
import json
import time
import urllib.parse

import requests

from twitterwebsearch.errors import TwitterWebSearchError
from twitterwebsearch.parser import parse_search_results


TWITTER_PROFILE_URL = 'https://twitter.com/{term}'
TWITTER_PROFILE_MORE_URL = 'https://twitter.com/i/profiles/show/{term}/timeline?include_available_features=1&include_entities=1&max_position={max_position}'
TWITTER_SEARCH_URL = 'https://twitter.com/search?q={term}&src=typd&vertical=default&f=tweets'
TWITTER_SEARCH_MORE_URL = 'https://twitter.com/i/search/timeline?q={term}&src=typd&vertical=default&f=tweets&include_available_features=1&include_entities=1&max_position={max_position}'

USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/39.0.2171.71 Safari/537.36 Edge/12.0'

DEFAULT_SLEEP = 0.5
REQUEST_TIMEOUT = 30


def find_value(html, key):
    marker = html.find(key)
    if marker == -1:
        return ''
    pos_begin = marker + len(key) + 2
    pos_end = html.find('"', pos_begin)
    if pos_end == -1:
        return ''
    return html[pos_begin: pos_end]


def _request_text(url):
    try:
        response = requests.get(
            url,
            headers={'User-agent': USER_AGENT},
            timeout=REQUEST_TIMEOUT,
        )
    except requests.RequestException as exc:
        raise TwitterWebSearchError(
            "Could not reach Twitter: %s" % exc
        ) from exc
    if response.status_code != 200:
        raise TwitterWebSearchError(
            "Twitter returned HTTP %s for %s" % (response.status_code, url)
        )
    return response.text


def download_tweets(search=None, profile=None, sleep=DEFAULT_SLEEP):
    assert search or profile

    term = (search or profile)
    url = TWITTER_SEARCH_URL if search else TWITTER_PROFILE_URL
    url_more = TWITTER_SEARCH_MORE_URL if search else TWITTER_PROFILE_MORE_URL
    quoted_term = urllib.parse.quote_plus(term)

    response = _request_text(url.format(term=quoted_term))
    min_position = find_value(response, 'data-min-position')

    for tweet in parse_search_results(response):
        yield tweet

    has_more_items = True
    seen_positions = set()
    while has_more_items:
        if not min_position or min_position in seen_positions:
            break
        seen_positions.add(min_position)

        response = _request_text(url_more.format(
            term=quoted_term, max_position=min_position
        ))
        try:
            response_dict = json.loads(response)
        except ValueError as exc:
            snippet = response[:200].replace('\n', ' ').strip()
            raise TwitterWebSearchError(
                "Twitter did not return JSON for the timeline request "
                "(it may be showing a login or error page). "
                "Response starts with: %r" % snippet
            ) from exc

        if not isinstance(response_dict, dict) or 'items_html' not in response_dict:
            raise TwitterWebSearchError(
                "Unexpected timeline payload: missing 'items_html'"
            )

        next_position = response_dict.get('min_position', '')
        if profile:
            has_more_items = bool(response_dict.get('has_more_items'))
        else:
            has_more_items = bool(next_position) and next_position != min_position

        for tweet in parse_search_results(response_dict['items_html']):
            yield tweet

        min_position = next_position
        time.sleep(sleep)


def search(query):
    for tweet in download_tweets(search=query):
        yield tweet
