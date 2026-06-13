"""
Modern Module for saving, loading, and streaming stored Tweet objects.
"""
import json
from twitterwebsearch.parser import parse_search_results

def read_search_results(path):
    """
    Reads a raw cached string or HTML file asset and routes it through
    the parser generator stream to recreate matching structural dicts.
    """
    with open(path, 'r', encoding='utf-8') as fh:
        raw_data = fh.read()
        # Yield processed dictionaries sequentially matching original generator logic
        yield from parse_search_results(raw_data)

def save_tweets(tweets, path):
    """
    Saves an iterable collection of parsed tweet dictionaries
    into a clean Line-delimited JSON format file.
    """
    with open(path, 'w', encoding='utf-8') as fh:
        for tweet in tweets:
            # Replaced Python 2 print redirect with standard write operations
            fh.write(json.dumps(tweet) + '\n')

def load_tweets(path):
    """
    Sequentially yields individual lines decoded back from
    Line-delimited JSON archive text documents.
    """
    with open(path, 'r', encoding='utf-8') as fh:
        for line in fh:
            if line.strip():  # Skips blank space padding safe margins
                yield json.loads(line)
