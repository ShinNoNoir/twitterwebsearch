# twitterwebsearch

A Python package for searching tweets using Twitter/X's internal API.
Useful for finding tweets that are not available through the official API,
including older tweets and advanced search queries.

**Note:** Twitter (now X) requires authentication for search. You will need
to provide browser cookies from a logged-in x.com session.

## Installation

```
pip install https://github.com/ShinNoNoir/twitterwebsearch/archive/master.zip
```

## Requirements

- Python >= 3.7
- `requests` library

## Authentication

Twitter/X requires authentication for search. To authenticate:

1. Log into [x.com](https://x.com) in your browser
2. Open Developer Tools (F12) > Application > Cookies > https://x.com
3. Copy the values of `ct0` and `auth_token` cookies
4. Pass them to the search function as shown below

## Usage

```python
import json
import twitterwebsearch

QUERY = '@shinnonoir since:2024-01-20 until:2024-02-01'
COOKIES = 'ct0=YOUR_CT0_VALUE; auth_token=YOUR_AUTH_TOKEN'

def main():
    tweets = twitterwebsearch.search(QUERY, cookies=COOKIES)
    tweets = list(tweets)
    print(json.dumps(tweets, indent=2))

if __name__ == '__main__':
    main()
```

### Using a dict for cookies

```python
cookies = {
    'ct0': 'YOUR_CT0_VALUE',
    'auth_token': 'YOUR_AUTH_TOKEN',
}
tweets = list(twitterwebsearch.search(query, cookies=cookies))
```

### Guest access (limited)

The library will attempt guest access if no cookies are provided,
but this is often rate-limited or blocked by Twitter/X:

```python
# May fail with rate limiting or auth errors
tweets = list(twitterwebsearch.search(query))
```

## Tweet data format

Each tweet is a dictionary with the following keys:

| Key | Type | Description |
|-----|------|-------------|
| `tweet_id` | str | Unique tweet identifier |
| `permalink` | str | Path to the tweet (e.g., `/user/status/123`) |
| `screen_name` | str | Twitter handle |
| `name` | str | Display name |
| `user_id` | str | User identifier |
| `lang` | str | Tweet language code |
| `tweet_text` | str | Full text of the tweet |
| `urls` | list | Expanded URLs in the tweet |
| `mentions` | list | @mentions in the tweet |
| `retweet_count` | int | Number of retweets |
| `favorite_count` | int | Number of likes |
| `reply_count` | int | Number of replies |
| `quote_count` | int | Number of quote tweets |
| `timestamp` | float | Unix timestamp (UTC) |

## Changelog

### v0.3.0
- Complete rewrite for modern Twitter/X (GraphQL API)
- Ported to Python 3 (fixes #12)
- Added authentication support via browser cookies
- Removed `beautifulsoup4` dependency
- Added automatic GraphQL query ID extraction
- Better error handling with informative messages