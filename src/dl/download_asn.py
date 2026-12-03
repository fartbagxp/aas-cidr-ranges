## Generic ASN-based downloader for providers that do not publish an official
## machine-readable IP range file (most Chinese and European cloud providers).
##
## Announced prefixes are pulled from the RIPEstat Data API:
## https://stat.ripe.net/docs/02.data-api/announced-prefixes.html
##
## Note that BGP announcements describe everything a provider announces, not
## just customer-facing service ranges, so there is no service/region tagging
## like the official feeds provide.
##
## Alternative sources for cross-checking: bgp.tools, RADb whois, e.g.
## whois -h whois.radb.net -- '-i origin AS16276' | grep -Eo "([0-9.]+){4}/[0-9]+"

import requests

class AsnCidrDownloader():

  def get_config(self):
    config = [
      {
        "for": "Alibaba Cloud (international)",
        "asn": "AS45102",
        "name": "asn-alibaba-as45102.json"
      },
      {
        "for": "Alibaba Cloud (China)",
        "asn": "AS37963",
        "name": "asn-alibaba-as37963.json"
      },
      {
        "for": "Tencent Cloud (international)",
        "asn": "AS132203",
        "name": "asn-tencent-as132203.json"
      },
      {
        "for": "Tencent Cloud (China)",
        "asn": "AS45090",
        "name": "asn-tencent-as45090.json"
      },
      {
        "for": "Huawei Cloud",
        "asn": "AS136907",
        "name": "asn-huawei-as136907.json"
      },
      {
        "for": "Baidu Cloud",
        "asn": "AS38365",
        "name": "asn-baidu-as38365.json"
      },
      {
        "for": "OVHcloud",
        "asn": "AS16276",
        "name": "asn-ovh-as16276.json"
      },
      {
        "for": "OVHcloud (US)",
        "asn": "AS35540",
        "name": "asn-ovh-as35540.json"
      },
      {
        "for": "Hetzner",
        "asn": "AS24940",
        "name": "asn-hetzner-as24940.json"
      },
      {
        "for": "Scaleway",
        "asn": "AS12876",
        "name": "asn-scaleway-as12876.json"
      },
      {
        "for": "IONOS",
        "asn": "AS8560",
        "name": "asn-ionos-as8560.json"
      },
      # AI labs, neoclouds and AI inference providers. "segments" uses the
      # labels these companies use for themselves, primary first:
      # hyperscaler | neocloud | frontier-lab | intermediary | big-tech
      # (see data/classification.json).
      {
        "for": "Meta (Facebook, Instagram, WhatsApp, Meta AI crawlers)",
        "asn": "AS32934",
        "name": "asn-meta-as32934.json",
        "segments": ["hyperscaler", "frontier-lab"],
        "segmentNote": "Meta documents AS32934 as the way to verify Meta-ExternalAgent and other crawlers"
      },
      {
        "for": "Anthropic",
        "asn": "AS399358",
        "name": "asn-anthropic-as399358.json",
        "segments": ["frontier-lab"],
        "segmentNote": "API and outbound tool-call (MCP connector, web fetch) ranges"
      },
      {
        "for": "OpenAI",
        "asn": "AS401864",
        "name": "asn-openai-as401864.json",
        "segments": ["frontier-lab"],
        "segmentNote": "registered; no prefixes announced as of 2026-12"
      },
      {
        "for": "xAI",
        "asn": "AS400297",
        "name": "asn-xai-as400297.json",
        "segments": ["frontier-lab"]
      },
      {
        "for": "Mistral AI (HQ)",
        "asn": "AS212949",
        "name": "asn-mistral-as212949.json",
        "segments": ["frontier-lab"]
      },
      {
        "for": "Mistral Compute",
        "asn": "AS209952",
        "name": "asn-mistral-as209952.json",
        "segments": ["frontier-lab", "neocloud"],
        "segmentNote": "Mistral's own GPU cloud"
      },
      {
        "for": "CoreWeave",
        "asn": "AS33425",
        "name": "asn-coreweave-as33425.json",
        "segments": ["neocloud"]
      },
      {
        "for": "Crusoe",
        "asn": "AS26356",
        "name": "asn-crusoe-as26356.json",
        "segments": ["neocloud"]
      },
      {
        "for": "Crusoe",
        "asn": "AS401405",
        "name": "asn-crusoe-as401405.json",
        "segments": ["neocloud"]
      },
      {
        "for": "Nebius",
        "asn": "AS213291",
        "name": "asn-nebius-as213291.json",
        "segments": ["neocloud"]
      },
      {
        "for": "Nebius",
        "asn": "AS200632",
        "name": "asn-nebius-as200632.json",
        "segments": ["neocloud"]
      },
      {
        "for": "Nebius (Madrid)",
        "asn": "AS203326",
        "name": "asn-nebius-as203326.json",
        "segments": ["neocloud"]
      },
      {
        "for": "Nebius (Israel)",
        "asn": "AS210560",
        "name": "asn-nebius-as210560.json",
        "segments": ["neocloud"]
      },
      {
        "for": "Nebius (UK)",
        "asn": "AS211318",
        "name": "asn-nebius-as211318.json",
        "segments": ["neocloud"]
      },
      {
        "for": "Nebius",
        "asn": "AS214415",
        "name": "asn-nebius-as214415.json",
        "segments": ["neocloud"]
      },
      {
        "for": "Voltage Park",
        "asn": "AS46082",
        "name": "asn-voltagepark-as46082.json",
        "segments": ["neocloud"]
      },
      {
        "for": "TensorWave",
        "asn": "AS401319",
        "name": "asn-tensorwave-as401319.json",
        "segments": ["neocloud"],
        "segmentNote": "AMD GPU cloud"
      },
      {
        "for": "Fluidstack",
        "asn": "AS23112",
        "name": "asn-fluidstack-as23112.json",
        "segments": ["neocloud"]
      },
      {
        "for": "Nscale",
        "asn": "AS214659",
        "name": "asn-nscale-as214659.json",
        "segments": ["neocloud"]
      },
      {
        "for": "Nscale",
        "asn": "AS215682",
        "name": "asn-nscale-as215682.json",
        "segments": ["neocloud"]
      },
      {
        "for": "Together AI",
        "asn": "AS401506",
        "name": "asn-together-as401506.json",
        "segments": ["neocloud", "intermediary"],
        "segmentNote": "GPU clusters plus serverless inference of open models"
      },
      {
        "for": "Together AI (infrastructure)",
        "asn": "AS36346",
        "name": "asn-together-as36346.json",
        "segments": ["neocloud", "intermediary"],
        "segmentNote": "GPU clusters plus serverless inference of open models"
      },
      {
        "for": "Core42 (G42)",
        "asn": "AS218669",
        "name": "asn-core42-as218669.json",
        "segments": ["neocloud"],
        "segmentNote": "sovereign AI cloud (UAE)"
      },
      {
        "for": "HUMAIN",
        "asn": "AS197858",
        "name": "asn-humain-as197858.json",
        "segments": ["neocloud"],
        "segmentNote": "sovereign AI cloud (Saudi Arabia)"
      },
      {
        "for": "Groq (GroqCloud)",
        "asn": "AS40214",
        "name": "asn-groq-as40214.json",
        "segments": ["intermediary"],
        "segmentNote": "AI inference provider serving open models"
      },
      {
        "for": "SambaNova",
        "asn": "AS400215",
        "name": "asn-sambanova-as400215.json",
        "segments": ["intermediary"],
        "segmentNote": "AI inference provider serving open models"
      }
    ]
    return config

  def get_range(self, info):
    try:
      URL = 'https://stat.ripe.net/data/announced-prefixes/data.json'
      params = {'resource': info['asn'], 'sourceapp': 'aas-cidr-ranges'}
      r = requests.get(url=URL, params=params)
      data = r.json()
      data['for'] = info['for']
      data['asn'] = info['asn']
      if 'segments' in info:
        data['segments'] = info['segments']
      if info.get('segmentNote'):
        data['segmentNote'] = info['segmentNote']
      return data
    except requests.exceptions.RequestException as e:
      print(f"Failure to scrape RIPEstat announced prefixes for {info['asn']}, error was {e}")
      return None
