"""
Modern Python 3 Quickstart Example using Tweepy (X API v2)
"""

import json
import tweepy

# Paste your official X Developer Credentials here
BEARER_TOKEN = "YOUR_X_BEARER_TOKEN"

# ~~~Note: Searching older tweets requires Academic/Premium API archive access.~~~
# Free/Basic tiers search the last 7 days.
QUERY = "@shinnonoir"


def save_tweets(tweets_data, filename):
    """Saves a list of dictionaries into a line-delimited JSON file."""
    with open(filename, 'w', encoding='utf-8') as f:
        for tweet in tweets_data:
            f.write(json.dumps(tweet) + '\n')


def load_tweets(filename):
    """Loads tweets from a line-delimited JSON file."""
    tweets_data = []
    with open(filename, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                tweets_data.append(json.loads(line))
    return tweets_data


def main():
    # Initialize the modern authorized X Client
    client = tweepy.Client(bearer_token=BEARER_TOKEN)

    print(f"Searching for tweets matching: '{QUERY}'...")

    # Fetch recent tweets
    response = client.search_recent_tweets(query=QUERY, max_results=10)

    # Extract data if tweets are found
    tweets_list = []
    if response.data:
        for tweet in response.data:
            # Structuring into a standard dictionary format
            tweet_dict = {
                "id": tweet.id,
                "text": tweet.text
            }
            tweets_list.append(tweet_dict)

    # Pretty print the collected tweets
    print(json.dumps(tweets_list, indent=2))

    # Save and reload test matching the original flow
    output_file = 'example.ljson'
    save_tweets(tweets_list, output_file)
    loaded_tweets = load_tweets(output_file)

    # Verify the structure matches perfectly
    assert loaded_tweets == tweets_list
    print(f"\nSuccess! Successfully saved and verified {len(loaded_tweets)} tweets.")


if __name__ == '__main__':
    main()