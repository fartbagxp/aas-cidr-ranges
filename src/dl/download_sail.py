## SAIL (draft-kelley-webbotauth-sail-00) is a TOML document served at
## /.well-known/sail that lists the IP prefixes a site's bots and agents
## egress from, grouped into named prefix_sets and mapped to services.
##
## Known publishers (checked 2026-12-19):
##   claude.com  - Claude-Agent (agentic browser use); claude.ai has none
##   openai.com  - openai-mcp / openai-connectors-oauth
## Not published by perplexity.ai, chatgpt.com, api.anthropic.com or
## api.openai.com.
##
## The TOML is converted to JSON so it sits alongside the other feeds.

import datetime
import tomllib

import requests


class SailCidrDownloader:

  def get_config(self):
    config = [
      {
        "for": "Anthropic SAIL (Claude-Agent agentic browser use egress)",
        "url": "https://claude.com/.well-known/sail",
        "name": "anthropic-sail.json",
        "segments": ["frontier-lab"]
      },
      {
        "for": "OpenAI SAIL (MCP and connector OAuth egress)",
        "url": "https://openai.com/.well-known/sail",
        "name": "openai-sail.json",
        "segments": ["frontier-lab"]
      }
    ]
    return config

  def _jsonable(self, value):
    if isinstance(value, dict):
      return {k: self._jsonable(v) for k, v in value.items()}
    if isinstance(value, list):
      return [self._jsonable(v) for v in value]
    if isinstance(value, (datetime.datetime, datetime.date, datetime.time)):
      return value.isoformat()
    return value

  def get_range(self, info):
    try:
      r = requests.get(url=info['url'], timeout=30)
      r.raise_for_status()
      data = self._jsonable(tomllib.loads(r.text))
      if 'prefix_sets' not in data:
        print(f"SAIL document for {info['for']} has no prefix_sets, skipping")
        return None
      data['for'] = info['for']
      data['segments'] = info['segments']
      return data
    except (requests.exceptions.RequestException, tomllib.TOMLDecodeError) as e:
      print(f"Failure to scrape SAIL endpoint for {info['for']}, error was {e}")
      return None
