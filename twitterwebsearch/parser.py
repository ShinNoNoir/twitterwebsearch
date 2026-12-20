"""
Parser module for parsing Twitter search results obtained through the web
interface.
"""
from bs4 import BeautifulSoup, SoupStrainer


def has_class(class_name):
    return lambda class_: bool(class_) and class_name in class_.split()


only_tweet_tags = SoupStrainer(
    'div', class_=has_class('tweet'), **{'data-tweet-id': True}
)


def _get_stats(footer_div, stats_type):
    if footer_div is None:
        return 0
    span = footer_div.find(
        'span', class_=has_class("ProfileTweet-action--%s" % stats_type)
    )
    if span is None:
        return 0
    count_span = span.find('span', class_=has_class("ProfileTweet-actionCount"))
    if count_span is None:
        return 0
    return int(count_span.get('data-tweet-stat-count', 0))


def parse_tweet_tag(tag, expand_emojis=True):
    tweet_id = tag.get('data-tweet-id')
    permalink = tag.get('data-permalink-path')
    screen_name = tag.get('data-screen-name')
    name = tag.get('data-name')
    user_id = tag.get('data-user-id')

    content_div = tag.find('div', class_=has_class('content'))
    if content_div is None:
        return None
    tweet_body_tag = content_div.find('p', class_=has_class('tweet-text'))

    if tweet_body_tag is None:
        # Might be a censored tweet, skip
        return None

    if expand_emojis:
        for emoji_tag in tweet_body_tag.find_all(class_='Emoji'):
            alt = emoji_tag.get('alt')
            if alt:
                emoji_tag.insert(0, alt)

    lang = tweet_body_tag.get('lang')
    tweet_text = tweet_body_tag.text

    urls = [
        a['data-expanded-url']
        for a in tweet_body_tag.find_all('a', class_=has_class('twitter-timeline-link'))
        if 'data-expanded-url' in a.attrs
    ]

    mentions = [
        a.text
        for a in tweet_body_tag.find_all('a', class_=has_class('twitter-atreply'))
    ]

    time_tag = content_div.find(attrs={'data-time-ms': True})
    timestamp = int(time_tag['data-time-ms']) / 1000.0 if time_tag else None

    footer_div = content_div.find('div', class_=has_class('stream-item-footer'))
    retweet_count = _get_stats(footer_div, 'retweet')
    favorite_count = _get_stats(footer_div, 'favorite')

    tweet = dict(tweet_id=tweet_id,
                 permalink=permalink,
                 screen_name=screen_name,
                 name=name,
                 user_id=user_id,
                 lang=lang,
                 tweet_text=tweet_text,
                 urls=urls,
                 mentions=mentions,
                 retweet_count=retweet_count,
                 favorite_count=favorite_count,
                 timestamp=timestamp)

    return tweet


def parse_search_results(html):
    if isinstance(html, bytes):
        html = html.decode('utf-8', errors='replace')
    soup_tweets = BeautifulSoup(html, 'html.parser', parse_only=only_tweet_tags)
    for tag in soup_tweets:
        tweet = parse_tweet_tag(tag)
        if tweet is not None:
            yield tweet
