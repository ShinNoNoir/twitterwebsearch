"""
Module for saving and loading Tweets.
"""
import json

from twitterwebsearch.parser import parse_search_results


def read_search_results(path):
    with open(path, 'r', encoding='utf-8') as fh:
        yield from parse_search_results(fh.read())


def save_tweets(tweets, path):
    with open(path, 'w', encoding='utf-8') as fh:
        for tweet in tweets:
            fh.write(json.dumps(tweet, ensure_ascii=False) + '\n')


def load_tweets(path):
    with open(path, 'r', encoding='utf-8') as fh:
        for line in fh:
            line = line.strip()
            if line:
                yield json.loads(line)
