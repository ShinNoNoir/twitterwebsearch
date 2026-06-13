"""
Modern module for searching and retrieving tweets using official twitter API v2 and Tweepy.
"""
import time
import tweepy

DEFAULT_SLEEP = 1.0


def download_tweets(bearer_token, search=None, profile=None, max_results=100, sleep=DEFAULT_SLEEP):

    assert search or profile, "You must provide either a search query or a profile username."

    client = tweepy.Client(bearer_token=bearer_token)

    # Format query for modern endpoints
    if profile and not search:
        query = f"from:{profile.strip('@')}"
    else:
        query = search

    try:
        # Use tweepy.Paginator to automatically handle tokens behind the scenes
        for page in tweepy.Paginator(client.search_recent_tweets, query=query, max_results=max_results):
            if page.data:
                for tweet in page.data:
                    tweet_dict = {
                        "id": tweet.id,
                        "text": tweet.text
                    }
                    yield tweet_dict

            time.sleep(sleep)

    except tweepy.TweepyException as e:
        print(f"\nAPI Request failed: {e}")
        raise


def search(bearer_token, query):
    """
    Main generator interface mirroring legacy usage.
    """
    yield from download_tweets(bearer_token=bearer_token, search=query)