"""
Modern module for processing and extracting deep metadata from Tweepy Tweet objects.
Replaces legacy BeautifulSoup HTML parsing logic completely.
"""
import datetime

def parse_tweepy_tweet(tweet, user_dict=None):
    """
    Extracts deep metadata fields matching the architecture of the legacy system,
    pulling data directly from modern Tweepy object classes.
    """
    # 1. Base Core Elements
    tweet_id = str(tweet.id)
    tweet_text = tweet.text

    # Language tracking (if requested in your expansions parameter)
    lang = getattr(tweet, 'lang', 'und')

    # 2. Extract Timestamp (Safely convert from datetime object to Epoch float)
    timestamp = None
    if tweet.created_at:
        if isinstance(tweet.created_at, datetime.datetime):
            timestamp = tweet.created_at.timestamp()

    # 3. Pull Engagement Stats (Likes and Retweets)
    public_metrics = getattr(tweet, 'public_metrics', {}) or {}
    retweet_count = public_metrics.get('retweet_count', 0)
    favorite_count = public_metrics.get('like_count', 0)

    # 4. Extract Entities (URLs and Mentions)
    entities = getattr(tweet, 'entities', {}) or {}

    # Map out URLs
    urls = []
    if 'urls' in entities:
        for url_obj in entities['urls']:
            urls.append(url_obj.get('expanded_url', url_obj.get('url')))

    # Map out Mentions (handles text string representation)
    mentions = []
    if 'mentions' in entities:
        for mention_obj in entities['mentions']:
            mentions.append(f"@{mention_obj.get('username')}")

    # 5. Connect User Profile Attributes (Requires include_user_data expansion)
    screen_name = ""
    name = ""
    user_id = str(tweet.author_id) if tweet.author_id else ""
    permalink = f"https://x.com/i/web/status/{tweet_id}"

    if user_dict and tweet.author_id in user_dict:
        user_info = user_dict[tweet.author_id]
        screen_name = user_info.username
        name = user_info.name
        permalink = f"https://x.com/{screen_name}/status/{tweet_id}"

    # Build response packet structural dictionary matching original layouts
    return dict(
        tweet_id=tweet_id,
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
        timestamp=timestamp
    )

def parse_search_results(response):
    """
    Generator wrapper accepting a modern Tweepy response payload.
    Maps out users and builds a stream output loop matching legacy behavior.
    """
    if not response or not response.data:
        return

    # Build a lookup map table linking user ids to their rich profile data
    user_dict = {}
    if response.includes and 'users' in response.includes:
        user_dict = {user.id: user for user in response.includes['users']}

    for tweet in response.data:
        parsed = parse_tweepy_tweet(tweet, user_dict)
        if parsed is not None:
            yield parsed