# twitterwebsearch
The goal of this Python package is to automate the process for finding tweets
older than several weeks.
These older tweets cannot be found using the Twitter search API, but can be
found through the web interface.

> **Note:** Twitter/X has changed its web interface significantly since this
> package was written. Unauthenticated timeline requests may now return an HTML
> login page instead of JSON. In that case the package raises
> `TwitterWebSearchError` with a readable message instead of failing with a raw
> JSON decoding error.

## Requirements

- Python 3.9+
- `beautifulsoup4` and `requests` (installed automatically)

## Installation

    pip install https://github.com/ShinNoNoir/twitterwebsearch/archive/master.zip

Or from a local checkout:

    pip install -e .

## Small example

```python
import json
import twitterwebsearch

QUERY = '@shinnonoir since:2010-01-20 until:2010-02-01'


def main():
    tweets = twitterwebsearch.search(QUERY)
    tweets = list(tweets)  # convert generator into list
    print(json.dumps(tweets, indent=2))


if __name__ == '__main__':
    main()
```

## Saving and loading tweets

```python
import twitterwebsearch
import twitterwebsearch.io

tweets = list(twitterwebsearch.search('@shinnonoir since:2010-01-20 until:2010-02-01'))
twitterwebsearch.io.save_tweets(tweets, 'example.ljson')
loaded = list(twitterwebsearch.io.load_tweets('example.ljson'))
assert loaded == tweets
```

## Tests

    python -m unittest discover -s tests -v
