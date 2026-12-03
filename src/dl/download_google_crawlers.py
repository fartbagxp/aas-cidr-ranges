## Google publishes the IP ranges of its crawlers and fetchers as JSON,
## separately from the Google Cloud ranges in gcp.json.
## Documentation: https://developers.google.com/crawling/docs/crawlers-fetchers/verify-google-requests
##
## Output files use a "googlebot-" prefix rather than "google-" so that
## downstream consumers (e.g. ipseek) keying on the leading token do not
## classify crawler traffic as Google Cloud infrastructure.

import requests


class GoogleCrawlerCidrDownloader:

  BASE = 'https://developers.google.com/static/search/apis/ipranges'

  def get_config(self):
    segments = ["hyperscaler", "frontier-lab"]
    config = [
      {
        "for": "Googlebot (common crawlers, respect robots.txt)",
        "url": f"{self.BASE}/googlebot.json",
        "name": "googlebot.json",
        "segments": segments
      },
      {
        "for": "Google special-case crawlers (e.g. AdsBot)",
        "url": f"{self.BASE}/special-crawlers.json",
        "name": "googlebot-special-crawlers.json",
        "segments": segments
      },
      {
        "for": "Google user-triggered fetchers (gae.googleusercontent.com)",
        "url": f"{self.BASE}/user-triggered-fetchers.json",
        "name": "googlebot-user-triggered-fetchers.json",
        "segments": segments
      },
      {
        "for": "Google user-triggered fetchers controlled by Google (google.com)",
        "url": f"{self.BASE}/user-triggered-fetchers-google.json",
        "name": "googlebot-user-triggered-fetchers-google.json",
        "segments": segments
      },
      {
        "for": "Google user-triggered agents (Google-Agent)",
        "url": "https://developers.google.com/static/crawling/ipranges/user-triggered-agents.json",
        "name": "googlebot-user-triggered-agents.json",
        "segments": segments
      }
    ]
    return config

  def get_range(self, info):
    try:
      r = requests.get(url=info['url'], timeout=30)
      data = r.json()
      data['for'] = info['for']
      data['segments'] = info['segments']
      return data
    except requests.exceptions.RequestException as e:
      print(f"Failure to scrape Google crawler IP range endpoint for {info['for']}, error was {e}")
      return None
