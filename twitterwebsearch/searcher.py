"""
Module for searching tweets using Twitter/X's internal GraphQL API.

Twitter/X now requires authentication for search. You can authenticate by
providing browser cookies extracted from a logged-in x.com session.
The library will attempt guest access first, but this is often rate-limited.
"""
import json
import time
import urllib.parse
import re

import requests

from twitterwebsearch.parser import parse_tweet_results


BEARER_TOKEN = (
    "AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs"
    "%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA"
)

GUEST_TOKEN_URL = "https://api.twitter.com/1.1/guest/activate.json"
GRAPHQL_SEARCH_URL = "https://x.com/i/api/graphql/{query_id}/SearchTimeline"

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
)

DEFAULT_SLEEP = 1.5
DEFAULT_COUNT = 20

SEARCH_FEATURES = {
    "rweb_tipjar_consumption_enabled": True,
    "responsive_web_graphql_exclude_directive_enabled": True,
    "verified_phone_label_enabled": False,
    "creator_subscriptions_tweet_preview_api_enabled": True,
    "responsive_web_graphql_timeline_navigation_enabled": True,
    "responsive_web_graphql_skip_user_profile_image_extensions_enabled": False,
    "communities_web_enable_tweet_community_results_fetch": True,
    "c9s_tweet_anatomy_moderator_badge_enabled": True,
    "articles_preview_enabled": True,
    "tweetypie_unmention_optimization_enabled": True,
    "responsive_web_edit_tweet_api_enabled": True,
    "graphql_is_translatable_rweb_tweet_is_translatable_enabled": True,
    "view_counts_everywhere_api_enabled": True,
    "longform_notetweets_consumption_enabled": True,
    "responsive_web_twitter_article_tweet_consumption_enabled": True,
    "tweet_awards_web_tipping_enabled": False,
    "creator_subscriptions_quote_tweet_preview_enabled": False,
    "freedom_of_speech_not_reach_fetch_enabled": True,
    "standardized_nudges_misinfo": True,
    "tweet_with_visibility_results_prefer_gql_limited_actions_policy_enabled": True,
    "rweb_video_timestamps_enabled": True,
    "longform_notetweets_rich_text_read_enabled": True,
    "longform_notetweets_inline_media_enabled": True,
    "responsive_web_enhance_cards_enabled": False,
}

# Fallback query ID for SearchTimeline (may need updating if Twitter changes it)
_FALLBACK_QUERY_ID = "gkjsKepM6gl_HmFWoWKfgg"


def _extract_query_id(session):
    """Try to extract the SearchTimeline query ID from Twitter/X JS bundles."""
    try:
        resp = session.get("https://x.com", headers={"User-Agent": USER_AGENT})
        resp.raise_for_status()

        js_urls = re.findall(
            r'https://abs\.twimg\.com/responsive-web/client-web[^"]+\.js',
            resp.text,
        )

        for js_url in js_urls[:8]:
            try:
                js_resp = session.get(js_url, timeout=10)
                for pattern in [
                    r'queryId:"([^"]+)"[^}]*operationName:"SearchTimeline"',
                    r'"SearchTimeline"[^}]*queryId:"([^"]+)"',
                    r'\{queryId:"([^"]+)",operationName:"SearchTimeline"',
                ]:
                    match = re.search(pattern, js_resp.text)
                    if match:
                        return match.group(1)
            except requests.RequestException:
                continue
    except requests.RequestException:
        pass

    return None


def _get_query_id(session):
    """Get the SearchTimeline query ID, with fallback."""
    query_id = _extract_query_id(session)
    return query_id or _FALLBACK_QUERY_ID


def _create_session(cookies=None):
    """Create a requests session with proper headers for Twitter/X API."""
    session = requests.Session()
    session.headers.update({
        "User-Agent": USER_AGENT,
        "Authorization": "Bearer " + BEARER_TOKEN,
        "Accept": "*/*",
        "Accept-Language": "en-US,en;q=0.5",
        "x-twitter-active-user": "yes",
        "x-twitter-client-language": "en",
    })

    if cookies:
        if isinstance(cookies, str):
            for item in cookies.split(";"):
                item = item.strip()
                if "=" in item:
                    key, value = item.split("=", 1)
                    session.cookies.set(key.strip(), value.strip())
        elif isinstance(cookies, dict):
            session.cookies.update(cookies)

        ct0 = session.cookies.get("ct0", "")
        if ct0:
            session.headers["x-csrf-token"] = ct0
    else:
        # Try guest token for unauthenticated access
        try:
            resp = session.post(GUEST_TOKEN_URL)
            if resp.status_code == 200:
                guest_token = resp.json().get("guest_token")
                if guest_token:
                    session.headers["x-guest-token"] = guest_token
        except requests.RequestException:
            pass

    return session


def download_tweets(query, cookies=None, sleep=DEFAULT_SLEEP, count=DEFAULT_COUNT):
    """Download tweets matching the given search query.

    Args:
        query: Search query string (same syntax as Twitter/X web search).
        cookies: Optional authentication cookies (string or dict).
        sleep: Seconds to sleep between pagination requests.
        count: Number of tweets to fetch per request.

    Yields:
        dict: Tweet data dictionaries.
    """
    session = _create_session(cookies=cookies)
    query_id = _get_query_id(session)
    search_url = GRAPHQL_SEARCH_URL.format(query_id=query_id)

    cursor = None

    while True:
        variables = {
            "rawQuery": query,
            "count": count,
            "querySource": "typed_query",
            "product": "Latest",
        }
        if cursor:
            variables["cursor"] = cursor

        params = {
            "variables": json.dumps(variables, separators=(",", ":")),
            "features": json.dumps(SEARCH_FEATURES, separators=(",", ":")),
        }

        try:
            response = session.get(search_url, params=params)
        except requests.RequestException as e:
            raise RuntimeError("Request failed: " + str(e)) from e

        if response.status_code == 429:
            raise RuntimeError(
                "Rate limited by Twitter/X. Try again later or provide "
                "authentication cookies."
            )

        if response.status_code in (401, 403):
            raise RuntimeError(
                "Authentication required. Provide cookies from a logged-in "
                "x.com session.\n"
                "Example: twitterwebsearch.search(query, "
                "cookies='ct0=...; auth_token=...')"
            )

        if response.status_code != 200:
            raise RuntimeError(
                "Twitter/X API returned status %d: %s"
                % (response.status_code, response.text[:500])
            )

        try:
            data = response.json()
        except json.JSONDecodeError as e:
            raise RuntimeError(
                "Failed to decode JSON response. Twitter/X may have changed "
                "their API.\nResponse preview: " + response.text[:500]
            ) from e

        tweets, next_cursor = parse_tweet_results(data)

        tweet_count = 0
        for tweet in tweets:
            yield tweet
            tweet_count += 1

        if not next_cursor or tweet_count == 0:
            break

        cursor = next_cursor
        time.sleep(sleep)


def search(query, cookies=None, sleep=DEFAULT_SLEEP):
    """Search for tweets matching the given query.

    Args:
        query: Search query string (same syntax as Twitter/X web search).
               Examples: '@user since:2024-01-01 until:2024-02-01'
                         'keyword lang:en'
        cookies: Optional authentication cookies. Can be:
                 - A string: 'ct0=VALUE; auth_token=VALUE'
                 - A dict: {'ct0': 'VALUE', 'auth_token': 'VALUE'}
                 Extract these from browser dev tools while logged into x.com.
        sleep: Seconds to wait between pagination requests (default: 1.5).

    Yields:
        dict: Tweet data with keys: tweet_id, permalink, screen_name, name,
              user_id, lang, tweet_text, urls, mentions, retweet_count,
              favorite_count, reply_count, quote_count, timestamp.
    """
    yield from download_tweets(query, cookies=cookies, sleep=sleep)