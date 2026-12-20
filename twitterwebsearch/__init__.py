"""Search tweets through Twitter's legacy web search interface."""
from .errors import TwitterWebSearchError
from .parser import parse_search_results, parse_tweet_tag
from .searcher import download_tweets, search

__all__ = [
    "TwitterWebSearchError",
    "download_tweets",
    "parse_search_results",
    "parse_tweet_tag",
    "search",
]

__version__ = "0.3.0"
