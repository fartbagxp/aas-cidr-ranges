## OpenAI publishes the IP ranges used by its web crawlers and by its
## outbound agent/connector traffic directly as JSON.
## Documentation: https://platform.openai.com/docs/bots
##                https://developers.openai.com/api/docs/guides/ip-addresses

import requests


class OpenAICidrDownloader():

  def get_config(self):
    config = [
      {
        "for": "OpenAI GPTBot (training crawler)",
        "url": "https://openai.com/gptbot.json",
        "name": "openai-gptbot.json"
      },
      {
        "for": "OpenAI ChatGPT-User (plugin/browsing on behalf of a user)",
        "url": "https://openai.com/chatgpt-user.json",
        "name": "openai-chatgpt-user.json"
      },
      {
        "for": "OpenAI OAI-SearchBot (search crawler)",
        "url": "https://openai.com/searchbot.json",
        "name": "openai-searchbot.json"
      },
      {
        "for": "OpenAI ChatGPT agents (Codex cloud / ChatGPT agent egress)",
        "url": "https://openai.com/chatgpt-agents.json",
        "name": "openai-chatgpt-agents.json"
      },
      {
        "for": "OpenAI ChatGPT connectors (apps/MCP connector egress)",
        "url": "https://openai.com/chatgpt-connectors.json",
        "name": "openai-chatgpt-connectors.json"
      }
    ]
    for entry in config:
      entry['segments'] = ["frontier-lab"]
    return config

  def get_range(self, info):
    try:
      r = requests.get(url=info['url'], timeout=30)
      data = r.json()
      data['for'] = info['for']
      data['segments'] = info['segments']
      return data
    except requests.exceptions.RequestException as e:
      print(f"Failure to scrape OpenAI IP range endpoint for {info['for']}, error was {e}")
      return None
