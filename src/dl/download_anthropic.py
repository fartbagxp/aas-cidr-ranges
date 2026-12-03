## Anthropic publishes the IP ranges used by its crawlers (ClaudeBot,
## Claude-User, Claude-SearchBot) directly as JSON. The file is a single
## combined list and is not split per bot.
## Feed: https://claude.com/crawling/bots.json
##
## Anthropic API inbound/outbound addresses (160.79.104.0/23, 2607:6bc0::/48)
## are documented at https://docs.anthropic.com/en/api/ip-addresses but are
## not published as a machine-readable feed; they are covered by the
## asn-anthropic-as399358.json ASN file instead.

import requests


class AnthropicCidrDownloader:

  def get_config(self):
    config = [
      {
        "for": "Anthropic crawlers (ClaudeBot, Claude-User, Claude-SearchBot)",
        "url": "https://claude.com/crawling/bots.json",
        "name": "anthropic-bots.json",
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
      print(f"Failure to scrape Anthropic IP range endpoint for {info['for']}, error was {e}")
      return None
