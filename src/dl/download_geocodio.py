## Geocodio publishes the IP addresses of its API and dashboard hosts as
## plain text, with comment lines naming each group (Standard, Enterprise).
## Webhooks may come from addresses not in this list.
## Feed: https://api.geocod.io/ip_addresses.txt

import requests


class GeocodioCidrDownloader:

  def __init__(self):
    self.source = 'https://api.geocod.io/ip_addresses.txt'

  def get_range(self):
    try:
      r = requests.get(url=self.source, timeout=30)
      r.raise_for_status()
      return r.text
    except requests.exceptions.RequestException as e:
      print(f'Failure to scrape Geocodio IP range endpoint, error was {e}')
      return None
