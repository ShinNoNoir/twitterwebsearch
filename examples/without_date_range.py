"""
Modern Python 3 Example without date range using Tweepy Paginator.
"""

import time
import tweepy

# Paste your official twitter developer credentials here
BEARER_TOKEN = "YOUR_X_BEARER_TOKEN"

QUERY = 'president'
CUTOFF = 500


def main():
    # Search the modern authorized twitter client
    client = tweepy.Client(bearer_token=BEARER_TOKEN)

    start_time = time.time()
    tweet_count = 0

    print(f"Starting crawl for query: '{QUERY}'...")

    try:
        for page in tweepy.Paginator(client.search_recent_tweets, query=QUERY, max_results=100):
            if page.data:
                for tweet in page.data:
                    tweet_count += 1

                    print(f"{tweet_count} tweets crawled...\r", end="", flush=True)

                    if tweet_count >= CUTOFF:
                        break

            # Break out of the outer loop if breaks
            if tweet_count >= CUTOFF:
                break

    except tweepy.TweepyException as e:
        print(f"\nAn error occurred during API execution: {e}")

    end_time = time.time()

    print(f"\nTook {end_time - start_time:.2f} seconds")


if __name__ == '__main__':
    main()
