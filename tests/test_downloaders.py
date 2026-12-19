'''
Unit tests for the vendor-published collectors sourced from
https://github.com/lord-alfred/ipranges (used here as a discovery aid for
which vendors publish their own IP ranges directly, not as a data source
itself). Every collector under test hits an endpoint published by the
vendor -- no RADB/RIPE whois lookups and no third-party aggregators such as
SecOps-Institute.

HTTP calls are mocked so these tests run offline and deterministically.
'''

import json

import requests

from src.dl.download_anthropic import AnthropicCidrDownloader
from src.dl.download_apple import AppleCidrDownloader
from src.dl.download_asn import AsnCidrDownloader
from src.dl.download_bing import BingCidrDownloader
from src.dl.download_duckduckgo import DuckDuckGoCidrDownloader
from src.dl.download_geocodio import GeocodioCidrDownloader
from src.dl.download_google_crawlers import GoogleCrawlerCidrDownloader
from src.dl.download_mistral import MistralCidrDownloader
from src.dl.download_openai import OpenAICidrDownloader
from src.dl.download_perplexity import PerplexityCidrDownloader
from src.dl.download_sail import SailCidrDownloader
from src.dl.download_statuscake import StatusCakeCidrDownloader
from src.dl.download_telegram import TelegramCidrDownloader


class FakeResponse:
    def __init__(self, text='', json_data=None, status_code=200):
        self.text = text
        self._json_data = json_data
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.exceptions.HTTPError(f'{self.status_code} error')

    def json(self):
        if self._json_data is None:
            return json.loads(self.text)
        return self._json_data


class TestOpenAI:
    def test_get_range_tags_bot(self, monkeypatch):
        payload = {'creationTime': '2026-01-01', 'prefixes': [{'ipv4Prefix': '203.0.113.0/24'}]}

        def fake_get(url, timeout=30):
            assert url == 'https://openai.com/gptbot.json'
            return FakeResponse(json_data=payload)

        monkeypatch.setattr(requests, 'get', fake_get)

        downloader = OpenAICidrDownloader()
        config = downloader.get_config()
        gptbot = next(c for c in config if c['name'] == 'openai-gptbot.json')
        result = downloader.get_range(gptbot)

        assert result['for'] == gptbot['for']
        assert result['segments'] == ['frontier-lab']
        assert result['prefixes'] == payload['prefixes']

    def test_get_config_has_bots_and_egress(self):
        downloader = OpenAICidrDownloader()
        names = {c['name'] for c in downloader.get_config()}
        assert names == {
            'openai-gptbot.json',
            'openai-chatgpt-user.json',
            'openai-searchbot.json',
            'openai-chatgpt-agents.json',
            'openai-chatgpt-connectors.json',
        }

    def test_get_range_returns_none_on_failure(self, monkeypatch):
        def fake_get(url, timeout=30):
            raise requests.exceptions.RequestException('boom')

        monkeypatch.setattr(requests, 'get', fake_get)

        downloader = OpenAICidrDownloader()
        config = downloader.get_config()[0]
        assert downloader.get_range(config) is None


class TestBing:
    def test_get_range(self, monkeypatch):
        payload = {'prefixes': [{'ipv4Prefix': '198.51.100.0/24'}]}

        def fake_get(url, timeout=30):
            assert url == 'https://www.bing.com/toolbox/bingbot.json'
            return FakeResponse(json_data=payload)

        monkeypatch.setattr(requests, 'get', fake_get)

        result = BingCidrDownloader().get_range()
        assert result == payload

    def test_get_range_returns_none_on_failure(self, monkeypatch):
        def fake_get(url, timeout=30):
            raise requests.exceptions.RequestException('boom')

        monkeypatch.setattr(requests, 'get', fake_get)
        assert BingCidrDownloader().get_range() is None


class TestTelegram:
    def test_get_range_splits_ipv4_and_ipv6(self, monkeypatch):
        text = '91.108.56.0/22\n149.154.160.0/20\n2001:b28:f23d::/48\n2a0a:f280::/32\n'

        def fake_get(url, timeout=30):
            assert url == 'https://core.telegram.org/resources/cidr.txt'
            return FakeResponse(text=text)

        monkeypatch.setattr(requests, 'get', fake_get)

        result = TelegramCidrDownloader().get_range()
        assert result['ipv4'] == ['149.154.160.0/20', '91.108.56.0/22']
        assert result['ipv6'] == ['2001:b28:f23d::/48', '2a0a:f280::/32']

    def test_get_range_returns_none_on_failure(self, monkeypatch):
        def fake_get(url, timeout=30):
            raise requests.exceptions.RequestException('boom')

        monkeypatch.setattr(requests, 'get', fake_get)
        assert TelegramCidrDownloader().get_range() is None


class TestDuckDuckGo:
    def test_get_config_has_two_bots(self):
        names = {c['name'] for c in DuckDuckGoCidrDownloader().get_config()}
        assert names == {
            'duckduckgo-duckduckbot.json',
            'duckduckgo-duckassistbot.json',
        }

    def test_get_range_tags_bot(self, monkeypatch):
        payload = {'prefixes': [{'ipv4Prefix': '104.43.54.127/32'}]}

        def fake_get(url, timeout=30):
            assert url == 'https://duckduckgo.com/duckduckbot.json'
            return FakeResponse(json_data=payload)

        monkeypatch.setattr(requests, 'get', fake_get)

        downloader = DuckDuckGoCidrDownloader()
        config = next(c for c in downloader.get_config() if c['name'] == 'duckduckgo-duckduckbot.json')
        result = downloader.get_range(config)
        assert result['for'] == config['for']
        assert result['prefixes'] == payload['prefixes']


class TestPerplexity:
    def test_get_config_has_two_bots(self):
        names = {c['name'] for c in PerplexityCidrDownloader().get_config()}
        assert names == {
            'perplexity-perplexitybot.json',
            'perplexity-user.json',
        }

    def test_get_range_tags_bot(self, monkeypatch):
        payload = {'prefixes': [{'ipv4Prefix': '107.20.236.150/32'}]}

        def fake_get(url, timeout=30):
            assert url == 'https://www.perplexity.ai/perplexitybot.json'
            return FakeResponse(json_data=payload)

        monkeypatch.setattr(requests, 'get', fake_get)

        downloader = PerplexityCidrDownloader()
        config = next(c for c in downloader.get_config() if c['name'] == 'perplexity-perplexitybot.json')
        result = downloader.get_range(config)
        assert result['for'] == config['for']
        assert result['prefixes'] == payload['prefixes']


class TestStatusCake:
    def test_get_range(self, monkeypatch):
        text = '146.190.20.113\n198.211.123.207\n'

        def fake_get(url, timeout=30):
            assert url == 'https://app.statuscake.com/Workfloor/Locations.php?format=txt'
            return FakeResponse(text=text)

        monkeypatch.setattr(requests, 'get', fake_get)

        result = StatusCakeCidrDownloader().get_range()
        assert result == text

    def test_get_range_returns_none_on_failure(self, monkeypatch):
        def fake_get(url, timeout=30):
            raise requests.exceptions.RequestException('boom')

        monkeypatch.setattr(requests, 'get', fake_get)
        assert StatusCakeCidrDownloader().get_range() is None


class TestGeocodio:
    def test_get_range(self, monkeypatch):
        text = '# Geocodio Standard\n148.251.180.143\n5.78.31.136\n'

        def fake_get(url, timeout=30):
            assert url == 'https://api.geocod.io/ip_addresses.txt'
            return FakeResponse(text=text)

        monkeypatch.setattr(requests, 'get', fake_get)
        assert GeocodioCidrDownloader().get_range() == text

    def test_get_range_returns_none_on_http_error(self, monkeypatch):
        def fake_get(url, timeout=30):
            return FakeResponse(text='Not Found', status_code=404)

        monkeypatch.setattr(requests, 'get', fake_get)
        assert GeocodioCidrDownloader().get_range() is None


SAIL_TOML = """schema        = "draft-kelley-webbotauth-sail-00"
modified      = 2026-11-14T02:20:00Z
expires_after = 3600

[[prefix_sets]]
name          = "agentic-browser-use"
exclusive     = true
ipv4_prefixes = ["192.0.2.1", "198.51.100.0/24"]
ipv6_prefixes = []

[[services]]
name        = "Claude-Agent"
exhaustive  = true
prefix_sets = ["agentic-browser-use"]
"""


class TestSail:
    def test_get_config_names(self):
        names = {c['name'] for c in SailCidrDownloader().get_config()}
        assert names == {'anthropic-sail.json', 'openai-sail.json'}

    def test_get_range_converts_toml_to_json(self, monkeypatch):
        def fake_get(url, timeout=30):
            assert url == 'https://claude.com/.well-known/sail'
            return FakeResponse(text=SAIL_TOML)

        monkeypatch.setattr(requests, 'get', fake_get)
        downloader = SailCidrDownloader()
        config = next(c for c in downloader.get_config() if c['name'] == 'anthropic-sail.json')
        result = downloader.get_range(config)

        # Must be serializable as-is; TOML datetimes become ISO strings.
        json.dumps(result)
        assert result['modified'] == '2026-11-14T02:20:00+00:00'
        assert result['prefix_sets'][0]['ipv4_prefixes'] == ['192.0.2.1', '198.51.100.0/24']
        assert result['services'][0]['name'] == 'Claude-Agent'
        assert result['for'] == config['for']
        assert result['segments'] == ['frontier-lab']

    def test_get_range_rejects_html_fallback(self, monkeypatch):
        # Some hosts (e.g. chatgpt.com) answer 200 with an HTML app shell.
        def fake_get(url, timeout=30):
            return FakeResponse(text='<!DOCTYPE html><html></html>')

        monkeypatch.setattr(requests, 'get', fake_get)
        downloader = SailCidrDownloader()
        assert downloader.get_range(downloader.get_config()[0]) is None

    def test_get_range_returns_none_on_http_error(self, monkeypatch):
        def fake_get(url, timeout=30):
            return FakeResponse(text='Not Found', status_code=404)

        monkeypatch.setattr(requests, 'get', fake_get)
        downloader = SailCidrDownloader()
        assert downloader.get_range(downloader.get_config()[0]) is None

    def test_segments_are_known(self):
        for c in SailCidrDownloader().get_config():
            assert c['segments'] and set(c['segments']) <= SEGMENTS, c['name']


SEGMENTS = {'hyperscaler', 'neocloud', 'frontier-lab', 'intermediary', 'big-tech'}

JSON_FEED_DOWNLOADERS = [
    (AnthropicCidrDownloader, {'anthropic-bots.json'}),
    (MistralCidrDownloader, {'mistral-mistralai-user.json', 'mistral-mistralai-index.json'}),
    (AppleCidrDownloader, {'apple-applebot.json'}),
    (GoogleCrawlerCidrDownloader, {
        'googlebot.json',
        'googlebot-special-crawlers.json',
        'googlebot-user-triggered-fetchers.json',
        'googlebot-user-triggered-fetchers-google.json',
        'googlebot-user-triggered-agents.json',
    }),
    (OpenAICidrDownloader, None),
]


class TestAiFeeds:
    def test_config_names(self):
        for cls, expected in JSON_FEED_DOWNLOADERS:
            if expected is not None:
                assert {c['name'] for c in cls().get_config()} == expected

    def test_segments_are_known(self):
        for cls, _ in JSON_FEED_DOWNLOADERS:
            for c in cls().get_config():
                assert c['segments'] and set(c['segments']) <= SEGMENTS, c['name']

    def test_google_crawler_files_avoid_google_prefix(self):
        # ipseek classifies a leading "google" token as cloud infrastructure.
        for c in GoogleCrawlerCidrDownloader().get_config():
            assert not c['name'].startswith('google-'), c['name']

    def test_get_range_tags_for_and_segments(self, monkeypatch):
        payload = {'creationTime': '2026-01-01', 'prefixes': [{'ipv4Prefix': '203.0.113.0/24'}]}

        def fake_get(url, timeout=30):
            return FakeResponse(json_data=dict(payload))

        monkeypatch.setattr(requests, 'get', fake_get)
        for cls, _ in JSON_FEED_DOWNLOADERS:
            downloader = cls()
            for c in downloader.get_config():
                result = downloader.get_range(c)
                assert result['for'] == c['for']
                assert result['segments'] == c['segments']
                assert result['prefixes'] == payload['prefixes']

    def test_get_range_returns_none_on_failure(self, monkeypatch):
        def fake_get(url, timeout=30):
            raise requests.exceptions.RequestException('boom')

        monkeypatch.setattr(requests, 'get', fake_get)
        for cls, _ in JSON_FEED_DOWNLOADERS:
            downloader = cls()
            assert downloader.get_range(downloader.get_config()[0]) is None


class TestAsnSegments:
    def test_names_unique_and_match_asn(self):
        config = AsnCidrDownloader().get_config()
        names = [c['name'] for c in config]
        assert len(names) == len(set(names))
        for c in config:
            assert c['name'].endswith(f"-{c['asn'].lower()}.json"), c['name']

    def test_segments_are_known(self):
        for c in AsnCidrDownloader().get_config():
            if 'segments' in c:
                assert c['segments'] and set(c['segments']) <= SEGMENTS, c['name']

    def test_get_range_passes_segments_through(self, monkeypatch):
        def fake_get(url, params=None, timeout=None):
            return FakeResponse(json_data={'data': {'prefixes': [{'prefix': '198.51.100.0/24'}]}})

        monkeypatch.setattr(requests, 'get', fake_get)
        downloader = AsnCidrDownloader()
        coreweave = next(c for c in downloader.get_config() if c['asn'] == 'AS33425')
        result = downloader.get_range(coreweave)
        assert result['segments'] == ['neocloud']
        assert result['asn'] == 'AS33425'

        hetzner = next(c for c in downloader.get_config() if c['asn'] == 'AS24940')
        assert 'segments' not in downloader.get_range(hetzner)
