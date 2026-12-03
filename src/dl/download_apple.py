## Apple publishes the IP ranges used by Applebot (search and
## Applebot-Extended, which governs Apple Intelligence training) as JSON.
## Documentation: https://support.apple.com/en-us/119829

import requests


class AppleCidrDownloader:

  def get_config(self):
    config = [
      {
        "for": "Applebot (Siri/Spotlight search, Applebot-Extended for Apple Intelligence)",
        "url": "https://search.developer.apple.com/applebot.json",
        "name": "apple-applebot.json",
        "segments": ["big-tech"]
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
      print(f"Failure to scrape Apple IP range endpoint for {info['for']}, error was {e}")
      return None
