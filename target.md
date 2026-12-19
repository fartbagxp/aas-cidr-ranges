# Target backlog

Providers not yet scraped, to be worked through one at a time. Endpoints marked
**verified** returned HTTP 200 on 2026-06-11. Discovery angle: FedRAMP marketplace
(https://www.fedramp.gov/marketplace/products/?view=cards) sorted by reuse, plus
major non-US clouds.

## Machine-readable feeds (easy wins, verified)

- [ ] **Google goog.json** — https://www.gstatic.com/ipranges/goog.json
      (all of Google; diff against cloud.json to isolate Workspace/services ranges —
      see data/README.md TODO "split Google ranges")

## HTML docs (need scrapers or periodic refresh)

- [ ] **IBM Cloud** — https://cloud.ibm.com/docs/cloud-infrastructure?topic=cloud-infrastructure-ibm-cloud-ip-ranges
      (timed out during verification; may be slow or gated)
- [ ] **Slack** — https://slack.com/help/articles/360001603387
      (egress mostly AWS; actual IPs served at my.slack.com, different page)
- [ ] **Adobe Experience Cloud / Sign** — https://helpx.adobe.com/sign/system-requirements.html
      (consistently timed out during fetch; may require different URL or be blocked)
- [ ] **Databricks** — per-region NAT/control-plane IPs scattered across region sub-pages;
      no single aggregation page found

## Login / portal required (defer)

- [ ] **ServiceNow** (top-reuse FedRAMP) — ranges only in support-portal KB, login required
- [ ] **Workday** — per-tenant docs, no public aggregate
- [ ] **Salesforce Government Cloud** — separate from ip-ranges.salesforce.com, KB only (login required)
- [ ] **Splunk Cloud** — docs return HTTP 403; per-stack, login required
- [ ] **Proofpoint** — https://help.proofpoint.com (per-cluster pages, login required)
- [ ] **Elastic Cloud** — per-region docs, login required to view actual IPs
- [ ] **Palo Alto Prisma Access** (FedRAMP SSE) — API needs tenant key
- [ ] **Netskope** (FedRAMP SSE) — per-tenant download URL
- [ ] **iboss** (FedRAMP SSE) — node ranges via support portal
- [ ] **Akamai CDN** — SiteShield/origin lists are portal-only;
      ASN-based fallback possible: AS36183, AS35994, AS35993, AS30675, AS23455,
      AS23454, AS22207, AS20189, AS18717, AS18680, AS17334, AS16702, AS16625, AS12222
      (Akamai Connected Cloud compute = Linode, already covered)
- [ ] **Snowflake** — per-account hostnames/IPs via SYSTEM$ALLOWLIST, no global feed

## ASN-based candidates (extend src/dl/download_asn.py config)

Already configured: Alibaba (AS45102, AS37963), Tencent (AS132203, AS45090),
Huawei (AS136907), Baidu (AS38365), OVHcloud (AS16276, AS35540),
Hetzner (AS24940), Scaleway (AS12876), IONOS (AS8560).

- [ ] **UpCloud** — AS202053
- [ ] **Exoscale** — AS61098
- [ ] **Open Telekom Cloud** (T-Systems) — confirm ASN before adding
- [ ] **StackIT** (Schwarz Group) — confirm ASN before adding
- [ ] **OUTSCALE** (Dassault, SecNumCloud) — confirm ASN before adding
- [ ] **Aruba Cloud** (IT) — confirm ASN before adding
- [ ] **Kingsoft Cloud** (CN) — confirm ASN before adding
- [x] **G42/Core42** (UAE) — AS218669, added with the AI ASN batch
- [ ] **Yandex Cloud** (AS200350, sanctions caveat) — optional

## AI labs and neoclouds (follow-ups)

First-party feeds (Anthropic, OpenAI agents/connectors, Mistral, Apple,
Google crawlers) and ASNs for CoreWeave, Crusoe, Nebius, Voltage Park,
TensorWave, Fluidstack, Nscale, Together AI, Groq, SambaNova, Core42, HUMAIN,
Meta, Anthropic, OpenAI, xAI and Mistral were added 2026-12-03.

- [ ] **Lambda** — ASN not found via RIPEstat name search; confirm on PeeringDB
- [ ] **RunPod** — AS402980 registered, nothing announced as of 2026-12-03
- [ ] **Cerebras, Hyperbolic, Vast.ai** — no ASN found; likely hosted on others
- [ ] **Amazonbot** — https://developer.amazon.com/amazonbot/ip-addresses/
      serves HTML, needs a scraper
- [ ] **Anthropic API** (160.79.104.0/23, 2607:6bc0::/48) — documented at
      https://docs.anthropic.com/en/api/ip-addresses, no JSON feed; covered by
      the AS399358 ASN file for now
- [x] **SAIL (`/.well-known/sail`)** — added 2026-12-19 via src/dl/download_sail.py
      for claude.com (Claude-Agent browser use) and openai.com (MCP / connectors).
      Not published by claude.ai, perplexity.ai, chatgpt.com, api.anthropic.com
      or api.openai.com; re-check periodically
- [ ] **xAI, Common Crawl (CCBot)** — no first-party IP feed published
- [ ] **Render** — per-region outbound ranges, dashboard only
- **Cohere** — AS36466 "Cohere Communications" is an unrelated telecom; do not add

## Dead / not applicable (do not add)

- **Edgio, StackPath** — defunct
- **Azure Germany** — cloud retired 2021; existing azure-germany.json is frozen
- **CircleCI** — old dl.circleci.com/static/ip-ranges.json returns 404; IP ranges
  feature now requires auth
- **UptimeRobot** — old locations.txt endpoint returns 404; find replacement
- **AWS China** — already inside aws.json (cn-north-1 / cn-northwest-1)
- **Box** — support article contains no IP data (verified 2026-06-11)
- **Qualys** — platform-identification page lists domains only, no IP ranges (verified 2026-06-11)
- **Sumo Logic** — collector FAQ contains no IP data, only domain names (verified 2026-06-11)
