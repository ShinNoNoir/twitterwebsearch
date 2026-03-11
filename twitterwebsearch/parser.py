"""
Parser module for extracting tweet data from Twitter/X GraphQL API responses.
"""
from datetime import datetime, timezone


def _parse_datetime(date_str):
    """Parse Twitter's datetime format to Unix timestamp."""
    try:
        dt = datetime.strptime(date_str, "%a %b %d %H:%M:%S +0000 %Y")
        dt = dt.replace(tzinfo=timezone.utc)
        return dt.timestamp()
    except (ValueError, TypeError):
        return None


def _extract_tweet(tweet_result):
    """Extract tweet data from a GraphQL tweet_results object."""
    if not tweet_result:
        return None

    result = tweet_result.get("result", {})

    # Handle tombstone tweets (deleted, suspended, etc.)
    if result.get("__typename") == "TweetTombstone":
        return None

    # Handle tweets with visibility results
    if result.get("__typename") == "TweetWithVisibilityResults":
        result = result.get("tweet", {})

    legacy = result.get("legacy", {})
    if not legacy:
        return None

    # Extract user info
    core = result.get("core", {})
    user_results = core.get("user_results", {}).get("result", {})
    user_legacy = user_results.get("legacy", {})

    tweet_id = legacy.get("id_str", result.get("rest_id", ""))
    screen_name = user_legacy.get("screen_name", "")
    name = user_legacy.get("name", "")
    user_id = user_results.get("rest_id", legacy.get("user_id_str", ""))

    tweet_text = legacy.get("full_text", "")
    lang = legacy.get("lang", "")

    # Extract URLs
    urls = []
    entities = legacy.get("entities", {})
    for url_entity in entities.get("urls", []):
        expanded = url_entity.get("expanded_url", url_entity.get("url", ""))
        if expanded:
            urls.append(expanded)

    # Extract mentions
    mentions = []
    for mention in entities.get("user_mentions", []):
        mention_name = mention.get("screen_name", "")
        if mention_name:
            mentions.append("@" + mention_name)

    # Stats
    retweet_count = legacy.get("retweet_count", 0)
    favorite_count = legacy.get("favorite_count", 0)
    reply_count = legacy.get("reply_count", 0)
    quote_count = legacy.get("quote_count", 0)

    # Timestamp
    timestamp = _parse_datetime(legacy.get("created_at"))

    permalink = ""
    if screen_name and tweet_id:
        permalink = "/" + screen_name + "/status/" + tweet_id

    tweet = {
        "tweet_id": tweet_id,
        "permalink": permalink,
        "screen_name": screen_name,
        "name": name,
        "user_id": user_id,
        "lang": lang,
        "tweet_text": tweet_text,
        "urls": urls,
        "mentions": mentions,
        "retweet_count": retweet_count,
        "favorite_count": favorite_count,
        "reply_count": reply_count,
        "quote_count": quote_count,
        "timestamp": timestamp,
    }

    return tweet


def parse_tweet_results(data):
    """Parse tweets and cursor from a SearchTimeline GraphQL response.

    Returns:
        tuple: (list of tweet dicts, next_cursor string or None)
    """
    tweets = []
    next_cursor = None

    try:
        instructions = (
            data.get("data", {})
            .get("search_by_raw_query", {})
            .get("search_timeline", {})
            .get("timeline", {})
            .get("instructions", [])
        )
    except (AttributeError, TypeError):
        return tweets, next_cursor

    for instruction in instructions:
        inst_type = instruction.get("type", "")

        if inst_type == "TimelineReplaceEntry":
            entry = instruction.get("entry")
            entries = [entry] if entry else []
        else:
            entries = instruction.get("entries", [])

        for entry in entries:
            entry_id = entry.get("entryId", "")
            content = entry.get("content", {})

            # Handle cursor entries
            if entry_id.startswith("cursor-bottom-") or content.get("cursorType") == "Bottom":
                next_cursor = content.get("value")
                continue

            if entry_id.startswith("cursor-top"):
                continue

            # Handle tweet entries
            entry_type = content.get("entryType", content.get("__typename", ""))

            if entry_type == "TimelineTimelineItem":
                item_content = content.get("itemContent", {})
                item_type = item_content.get("itemType", item_content.get("__typename", ""))
                if item_type in ("TimelineTweet",):
                    tweet_result = item_content.get("tweet_results", {})
                    tweet = _extract_tweet(tweet_result)
                    if tweet:
                        tweets.append(tweet)

            elif entry_type == "TimelineTimelineModule":
                # Module entries (e.g., conversation threads)
                items = content.get("items", [])
                for item in items:
                    item_content = item.get("item", {}).get("itemContent", {})
                    item_type = item_content.get("itemType", item_content.get("__typename", ""))
                    if item_type in ("TimelineTweet",):
                        tweet_result = item_content.get("tweet_results", {})
                        tweet = _extract_tweet(tweet_result)
                        if tweet:
                            tweets.append(tweet)

    return tweets, next_cursor