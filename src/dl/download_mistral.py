## Mistral AI publishes the IP ranges used by its fetchers directly as JSON.
## MistralAI-Training has no published IP list.
## Documentation: https://docs.mistral.ai/robots

import requests


class MistralCidrDownloader:

  def get_config(self):
    config = [
      {
        "for": "MistralAI-User (fetches on behalf of a Le Chat user)",
        "url": "https://mistral.ai/mistralai-user-ips.json",
        "name": "mistral-mistralai-user.json",
        "segments": ["frontier-lab"]
      },
      {
        "for": "MistralAI-Index (search index crawler)",
        "url": "https://mistral.ai/mistralai-index-ips.json",
        "name": "mistral-mistralai-index.json",
        "segments": ["frontier-lab"]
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
      print(f"Failure to scrape Mistral IP range endpoint for {info['for']}, error was {e}")
      return None
