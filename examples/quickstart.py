import json
import twitterwebsearch

QUERY = '@shinnonoir since:2024-01-20 until:2024-02-01'
# To authenticate, provide your browser cookies:
# COOKIES = 'ct0=YOUR_CT0_VALUE; auth_token=YOUR_AUTH_TOKEN'
COOKIES = None

def main():
    tweets = twitterwebsearch.search(QUERY, cookies=COOKIES)
    tweets = list(tweets)
    print(json.dumps(tweets, indent=2))

if __name__ == '__main__':
    main()