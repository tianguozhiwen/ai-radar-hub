#!/usr/bin/env python3
"""Generate static long-tail SEO comparison pages and update sitemap.xml.

Reads:
  - data/tools.json
  - data/site-config.json

Writes:
  - compare/index.html
  - compare/<slug>.html (6 curated comparison pages)
  - sitemap.xml

Usage:
  python3 scripts/generate_pages.py
"""

from __future__ import annotations

import html
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

ROOT = Path(__file__).resolve().parent.parent
TOOLS_PATH = ROOT / "data" / "tools.json"
CONFIG_PATH = ROOT / "data" / "site-config.json"
COMPARE_DIR = ROOT / "compare"
SITEMAP_PATH = ROOT / "sitemap.xml"


COMPARISONS = [
    {
        "slug": "n8n-vs-activepieces-vs-windmill",
        "short_title": "n8n vs Activepieces vs Windmill",
        "title": "n8n vs Activepieces vs Windmill (2026): Best Self-Hosted Zapier Alternative?",
        "meta_description": "Compare n8n, Activepieces, and Windmill by GitHub stars, licenses (Fair-Code vs MIT vs AGPL-3.0), AI agent nodes, and VPS hosting requirements.",
        "eyebrow": "Workflow Automation · Replaces Zapier & Make",
        "summary": "Side-by-side comparison of the three leading self-hosted workflow engines so you can cut $29–$100/mo Zapier or Make bills without picking the wrong license.",
        "repos": ["n8n-io/n8n", "activepieces/activepieces", "windmill-labs/windmill"],
        "verdicts": [
            (
                "Pick n8n if...",
                "You want the largest connector ecosystem (400+ nodes), visual AI Agent chains, and fast webhook prototyping on a $5 VPS—and you are not reselling n8n itself as a hosted SaaS.",
            ),
            (
                "Pick Activepieces if...",
                "You want a clean MIT-licensed TypeScript alternative to Zapier with zero fair-code ambiguity and native MCP / AI workflow pieces.",
            ),
            (
                "Pick Windmill if...",
                "Your team prefers real Python, TypeScript, Go, or Bash scripts versioned in Git, plus auto-generated internal UIs and high-throughput worker queues.",
            ),
        ],
        "gotchas": [
            "License check matters before commercial embedding: n8n uses the Sustainable Use License (fair-code), Activepieces core is MIT, and Windmill is AGPL-3.0.",
            "Webhook reverse proxy pitfall: always set WEBHOOK_URL and N8N_PROXY_HOPS=1 behind Caddy/Nginx, or OAuth callbacks and Stripe/Telegram triggers will silently point to localhost.",
            "Hardware sizing: a 2 vCPU / 4 GB RAM VPS comfortably handles n8n or Activepieces for most solo and small-team automations; add Postgres + Redis queue mode once you run concurrent heavy jobs.",
        ],
        "faqs": [
            (
                "Is n8n completely free when self-hosted?",
                "Yes for internal business and personal workflows under n8n's Sustainable Use License. You only need a paid license if you embed/resell n8n directly as a hosted multi-tenant SaaS or need enterprise SSO/RBAC features.",
            ),
            (
                "Which self-hosted Zapier alternative has the most permissive license?",
                "Activepieces is MIT-licensed for its core engine and pieces, making it the easiest option to embed or extend commercially without fair-code or copyleft obligations.",
            ),
            (
                "When should developers choose Windmill over n8n?",
                "Choose Windmill when your workflows are script-heavy (Python/TypeScript/Go), require Git-backed CI/CD, or need generated internal dashboards alongside scheduled jobs.",
            ),
        ],
    },
    {
        "slug": "ollama-vs-llamacpp-vs-vllm",
        "short_title": "Ollama vs llama.cpp vs vLLM",
        "title": "Ollama vs llama.cpp vs vLLM (2026): Which Local LLM Runner Should You Self-Host?",
        "meta_description": "Compare Ollama, llama.cpp, and vLLM on GitHub momentum, license, Apple Silicon vs NVIDIA GPU performance, context length traps, and concurrent serving.",
        "eyebrow": "Local LLM · Replaces Cloud Inference APIs",
        "summary": "Choose the right local inference engine for laptops, homelabs, or production GPU servers without hitting silent 4k context truncation or CUDA OOM crashes.",
        "repos": ["ollama/ollama", "ggml-org/llama.cpp", "vllm-project/vllm"],
        "verdicts": [
            (
                "Pick Ollama if...",
                "You want one-command model pulls, easy Docker Compose integration with Open WebUI / AnythingLLM, and single-user or small-team local serving on macOS or Linux.",
            ),
            (
                "Pick llama.cpp if...",
                "You want maximum low-level control over GGUF quantization, partial CPU+GPU layer offloading, edge/CPU-only boxes, or embedding inference inside a C/C++ app.",
            ),
            (
                "Pick vLLM if...",
                "You run dedicated Linux NVIDIA GPUs and need high-throughput concurrent serving with PagedAttention, continuous batching, and OpenAI-compatible production APIs.",
            ),
        ],
        "gotchas": [
            "Silent 4k context truncation in Ollama: OpenAI-compatible /v1 clients cannot override num_ctx per request—set OLLAMA_CONTEXT_LENGTH on the server or pin PARAMETER num_ctx in a Modelfile.",
            "Docker GPU passthrough: Ollama and vLLM containers require the NVIDIA Container Toolkit plus deploy.resources.reservations.devices in Compose, otherwise they fall back to slow CPU execution.",
            "Concurrency ceiling: Ollama is great for 1–3 concurrent streams, but once multiple agents or users hit your GPU simultaneously, vLLM's PagedAttention delivers dramatically higher throughput.",
        ],
        "faqs": [
            (
                "Does Ollama use llama.cpp under the hood?",
                "Yes, Ollama wraps llama.cpp (and additional engine backends) with a friendly CLI, model registry, automatic memory management, and REST API.",
            ),
            (
                "Can I run vLLM on an Apple Silicon Mac?",
                "vLLM is primarily engineered for Linux NVIDIA/AMD datacenter GPUs. On Apple Silicon Macs, Ollama or llama.cpp (with Metal acceleration) is significantly faster and easier to run.",
            ),
            (
                "Why do local RAG prompts get cut off in Ollama?",
                "Ollama defaults to a modest context window unless configured. Check active VRAM and context with `ollama ps` and increase OLLAMA_CONTEXT_LENGTH (and KV cache quantization if VRAM is tight).",
            ),
        ],
    },
    {
        "slug": "dify-vs-ragflow-vs-anythingllm",
        "short_title": "Dify vs RAGFlow vs AnythingLLM",
        "title": "Dify vs RAGFlow vs AnythingLLM (2026): Best Self-Hosted RAG & AI App Stack?",
        "meta_description": "Compare Dify, RAGFlow, and AnythingLLM for private PDF Q&A, table extraction, prompt workflows, Docker memory footprint, and open-source licenses.",
        "eyebrow": "RAG & AI App Builders · Replaces Private ChatGPT & Doc-QA SaaS",
        "summary": "Evaluate the top three self-hosted RAG workspaces—from zero-friction desktop/Docker chat to deep PDF table parsing and visual agent API publishing.",
        "repos": ["langgenius/dify", "infiniflow/ragflow", "Mintplex-Labs/anything-llm"],
        "verdicts": [
            (
                "Pick AnythingLLM if...",
                "You want the fastest zero-friction private workspace (desktop app or single Docker container) to chat with local PDFs, Ollama models, Qdrant, and MCP tools under an MIT license.",
            ),
            (
                "Pick RAGFlow if...",
                "Your documents are complex enterprise PDFs with multi-column layouts, dense tables, or scans where visual layout parsing and grounded chunk citations matter most.",
            ),
            (
                "Pick Dify if...",
                "You are building multi-step LLM apps, visual prompt/agent workflows, and OpenAI-compatible APIs for external products or internal portals.",
            ),
        ],
        "gotchas": [
            "RAM requirements differ sharply: AnythingLLM runs comfortably on 2–4 GB RAM, while full Dify or RAGFlow multi-container stacks (Postgres/Redis/Elasticsearch or Infinity) generally need 8–16 GB RAM.",
            "Dify Docker 502 Bad Gateway traps: verify plugin_daemon:5002 and sandbox:8194 are healthy on the same Docker network, and add internal service names to NO_PROXY if your host uses an outbound HTTP proxy.",
            "License differences: AnythingLLM is MIT, RAGFlow is Apache-2.0, and Dify uses the Dify Open Source License (Apache-2.0 with extra commercial multi-tenant/branding conditions).",
        ],
        "faqs": [
            (
                "Which self-hosted RAG tool handles messy PDF tables best?",
                "RAGFlow specializes in deep document layout recognition (tables, multi-column PDFs, scanned pages) with visual chunk inspection and clickable citations.",
            ),
            (
                "Which one is lightest to self-host on a small VPS?",
                "AnythingLLM has the smallest operational footprint and can run as a single Docker container paired with Ollama or an external LLM API.",
            ),
            (
                "Can Dify and AnythingLLM connect to a local Ollama instance?",
                "Yes. In Docker, connect them via a shared Compose network (`http://ollama:11434`) or `http://host.docker.internal:11434` rather than `localhost`, which points inside the app container.",
            ),
        ],
    },
    {
        "slug": "firecrawl-vs-crawl4ai-vs-playwright",
        "short_title": "Firecrawl vs Crawl4AI vs Playwright",
        "title": "Firecrawl vs Crawl4AI vs Playwright (2026): Open-Source AI Web Scraping Compared",
        "meta_description": "Compare Firecrawl, Crawl4AI, and Playwright for converting websites into clean LLM Markdown, RAG pipelines, browser automation, and Apache-2.0 vs AGPL-3.0 licenses.",
        "eyebrow": "Data & Scraping · Replaces Apify & Managed Crawl APIs",
        "summary": "Break down the trade-offs between turnkey Markdown crawl APIs, Python-native async LLM crawlers, and full programmatic browser control.",
        "repos": ["mendableai/firecrawl", "unclecode/crawl4ai", "microsoft/playwright"],
        "verdicts": [
            (
                "Pick Firecrawl if...",
                "You want a ready-made HTTP API that turns full sites into clean LLM-ready Markdown and structured JSON with minimal custom scraper code.",
            ),
            (
                "Pick Crawl4AI if...",
                "You build in Python, want an Apache-2.0 license, and need fast async crawling tailored specifically for RAG chunking, Markdown extraction, and custom browser hooks.",
            ),
            (
                "Pick Playwright if...",
                "You need deterministic multi-step browser interactions (logins, form submissions, downloads, trace debugging) or a foundation for MCP browser agents.",
            ),
        ],
        "gotchas": [
            "License check: Firecrawl is AGPL-3.0 (and some cloud features are hosted-only), whereas both Crawl4AI and Playwright are Apache-2.0.",
            "Memory spikes under headless Chromium: always cap browser concurrency and reuse contexts in Docker, and mount /dev/shm (shm_size: 2gb) to stop Chromium tab crashes.",
            "Anti-bot & compliance: headless browsers still respect robots/rate limits; add polite delays and caching so your RAG ingestion pipeline does not re-crawl static docs on every run.",
        ],
        "faqs": [
            (
                "Is Crawl4AI a drop-in replacement for Firecrawl?",
                "For Python RAG ingestion and Markdown extraction, Crawl4AI covers most single-page and site-crawling needs under Apache-2.0 without needing Firecrawl's multi-service queue setup.",
            ),
            (
                "When do I still need raw Playwright instead of an AI crawler?",
                "Whenever you need authenticated workflows, complex clicks/uploads, visual regression checks, or strict end-to-end reliability where deterministic selectors beat generic extraction.",
            ),
            (
                "How much RAM does a self-hosted scraping container need?",
                "Plan for at least 2–4 GB RAM (plus `shm_size: 2gb` in Docker Compose) when running concurrent headless Chromium workers.",
            ),
        ],
    },
    {
        "slug": "supabase-vs-pocketbase-vs-nocodb",
        "short_title": "Supabase vs PocketBase vs NocoDB",
        "title": "Supabase vs PocketBase vs NocoDB (2026): Self-Hosted Firebase & Airtable Alternatives",
        "meta_description": "Compare Supabase, PocketBase, and NocoDB for self-hosted Postgres + pgvector, single-binary SQLite backends, spreadsheet UIs, and Docker operational overhead.",
        "eyebrow": "Self-Host Backend & Ops · Replaces Firebase & Airtable",
        "summary": "Decide whether your self-hosted AI app needs a full Postgres + pgvector platform, a single-binary Go backend, or an Airtable-style spreadsheet over your database.",
        "repos": ["supabase/supabase", "pocketbase/pocketbase", "nocodb/nocodb"],
        "verdicts": [
            (
                "Pick Supabase if...",
                "You need production PostgreSQL, pgvector embeddings, row-level security, Auth, Storage, and Edge Functions—and have a 4–8 GB RAM VPS for its multi-container stack.",
            ),
            (
                "Pick PocketBase if...",
                "You want a tiny single-binary Go + embedded SQLite backend with Auth, realtime subscriptions, and an admin UI that runs effortlessly on a $4 VPS.",
            ),
            (
                "Pick NocoDB if...",
                "You want non-technical collaborators or automation workflows (like n8n) to edit Postgres/SQLite tables through a familiar Airtable-style spreadsheet + REST API.",
            ),
        ],
        "gotchas": [
            "Operational footprint: PocketBase is 1 binary (<50 MB RAM idle), NocoDB is 1–2 containers, while self-hosted Supabase runs ~10+ Docker services (Kong, GoTrue, PostgREST, Studio, Postgres).",
            "Vector search support: Supabase ships with Postgres + pgvector out of the box; PocketBase uses SQLite (great for structured app state, pair with Qdrant if you need high-scale vector search).",
            "Backup discipline: for PocketBase SQLite in production, enable WAL mode and scheduled Litestream or snapshot backups to S3/R2 so a disk issue never wipes user data.",
        ],
        "faqs": [
            (
                "Can PocketBase handle production AI side projects?",
                "Yes—thousands of indie apps run PocketBase on a single $5 VPS for auth, user records, and lightweight APIs, scaling comfortably to tens of thousands of requests per day.",
            ),
            (
                "Is self-hosted Supabase identical to Supabase Cloud?",
                "Core Postgres, pgvector, Auth, Storage, Realtime, and Studio are included via Docker Compose, though you manage upgrades, backups, and SMTP yourself.",
            ),
            (
                "Can I put NocoDB in front of an existing Supabase Postgres database?",
                "Yes. NocoDB connects directly to external PostgreSQL databases, giving your team an Airtable UI on top of your existing schema.",
            ),
        ],
    },
    {
        "slug": "cline-vs-roo-code",
        "short_title": "Cline vs Roo Code",
        "title": "Cline vs Roo Code (2026): Best Open-Source AI Coding Agent for VS Code?",
        "meta_description": "Compare Cline and Roo Code on GitHub activity, Apache-2.0 license, custom modes, MCP support, BYOK API cost control, and local Ollama compatibility.",
        "eyebrow": "AI Coding · Replaces Paid IDE Agent Subscriptions",
        "summary": "Compare the two most popular Apache-2.0 autonomous VS Code coding agents for BYOK API keys, local Ollama models, and MCP workflows.",
        "repos": ["cline/cline", "RooCodeInc/Roo-Code"],
        "verdicts": [
            (
                "Pick Cline if...",
                "You want the flagship upstream Apache-2.0 coding agent with broad community momentum, clean Plan/Act workflow, terminal + browser verification, and rock-solid MCP integration.",
            ),
            (
                "Pick Roo Code if...",
                "You want deeply customizable per-task agent modes (Architect, Code, Debug, Ask), per-mode model routing, and fine-grained auto-approval rules.",
            ),
        ],
        "gotchas": [
            "Local model sizing: autonomous coding agents send large tool schemas and file diffs. For local Ollama use, ensure at least a 32k context window (`OLLAMA_CONTEXT_LENGTH=32768`) and a strong tool-calling model, or pair a fast cloud model for planning with local models for simple edits.",
            "Token spend guardrails: both tools support BYOK APIs (OpenRouter, Anthropic, Gemini, LiteLLM). Set provider-level monthly budget caps or route through self-hosted LiteLLM so runaway loops cannot surprise your bill.",
            "Check release cadence: review the live GitHub Stars and latest push timestamp in the table below before standardizing across a team.",
        ],
        "faqs": [
            (
                "Are Cline and Roo Code both free and open source?",
                "Yes, both extensions are released under the Apache-2.0 license. You only pay for the LLM API tokens you bring (BYOK), or $0 when running local Ollama/vLLM models.",
            ),
            (
                "What is the main difference between Cline and Roo Code?",
                "Roo Code originally forked from Cline to add granular custom modes, different model assignments per mode, and power-user automation controls, while Cline focuses on a streamlined Plan/Act agent experience.",
            ),
            (
                "Do both support Model Context Protocol (MCP) servers?",
                "Yes, both extensions let you attach local or remote MCP servers so the coding agent can query docs, databases, browsers, or custom internal tools.",
            ),
        ],
    },
]


def esc(value: object) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


def format_stars(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.2f}M"
    if n >= 1000:
        return f"{n / 1000:.0f}k" if n >= 100_000 else f"{n / 1000:.1f}k"
    return str(n)


def append_utm(raw_url: str, utm_query: str) -> str:
    if not raw_url or not utm_query:
        return raw_url
    parsed = urlparse(raw_url)
    params = dict(parse_qsl(parsed.query, keep_blank_values=True))
    for k, v in parse_qsl(utm_query, keep_blank_values=True):
        params.setdefault(k, v)
    return urlunparse(parsed._replace(query=urlencode(params)))


def analytics_snippet(config: dict) -> str:
    analytics = config.get("analytics") or {}
    parts = []
    gc_code = str(analytics.get("goatcounterCode") or "").strip()
    if gc_code:
        parts.append(
            f'  <script data-goatcounter="https://{esc(gc_code)}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'
        )
    cf_token = str(analytics.get("cloudflareToken") or "").strip()
    if cf_token:
        beacon = esc(json.dumps({"token": cf_token}))
        parts.append(
            f'  <script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon="{beacon}"></script>'
        )
    return "\n".join(parts)


def hosting_section_html(config: dict, page_context: str) -> str:
    hosting = config.get("hosting") or {}
    providers = hosting.get("providers") or []
    if not providers:
        return ""
    cards = []
    for p in providers:
        slug = esc(p.get("slug", "host"))
        cards.append(
            f"""        <article class="host-card">
          <header class="host-card-head">
            <span class="pill pill-good">{esc(p.get("badge", "Recommended"))}</span>
            <h3>{esc(p.get("name"))}</h3>
            <span class="host-price">{esc(p.get("priceHint", ""))}</span>
          </header>
          <div class="host-card-body">
            <p><strong>Best for:</strong> {esc(p.get("bestFor", ""))}</p>
            <p class="muted-small">{esc(p.get("highlights", ""))}</p>
          </div>
          <footer>
            <a class="button-secondary" href="{esc(p.get("url", "#"))}" target="_blank" rel="sponsored noopener noreferrer" data-track-event="click-hosting-{slug}-{esc(page_context)}" data-track-title="Hosting: {esc(p.get("name"))} ({esc(page_context)})">{esc(p.get("cta", "Learn more"))} ↗</a>
          </footer>
        </article>"""
        )
    return f"""    <section class="content-section" aria-labelledby="hosting-heading">
      <div class="section-head">
        <h2 id="hosting-heading">{esc(hosting.get("title", "Recommended Hosting for Self-Hosted AI"))}</h2>
        <p class="section-lead">{esc(hosting.get("subtitle", ""))}</p>
      </div>
      <div class="host-grid">
{chr(10).join(cards)}
      </div>
      <p class="disclosure-note">{esc(hosting.get("disclosure", ""))}</p>
    </section>"""


def inline_tracker_script() -> str:
    return """  <script>
    document.addEventListener("click", (event) => {
      const target = event.target.closest("a[data-track-event]");
      if (!target) return;
      const path = target.dataset.trackEvent;
      const title = target.dataset.trackTitle || path;
      if (window.goatcounter && typeof window.goatcounter.count === "function") {
        window.goatcounter.count({ path, title, event: true });
      }
    });
  </script>"""


def render_comparison_page(comp: dict, tools_by_repo: dict[str, dict], updated: str, config: dict) -> str:
    site_url = config.get("siteUrl", "https://tianguozhiwen.github.io/ai-radar-hub/").rstrip("/")
    page_url = f"{site_url}/compare/{comp['slug']}.html"
    gumroad_url = append_utm(
        config.get("gumroadUrl", "https://tianguo6.gumroad.com/l/self-hosted-ai-starter-pack"),
        f"utm_source=ai-radar-hub&utm_medium=compare-{comp['slug']}&utm_campaign=starter-pack",
    )
    sponsor = config.get("sponsorship") or {}

    matched_tools = [tools_by_repo[r] for r in comp["repos"] if r in tools_by_repo]

    rows_html = []
    for t in matched_tools:
        lic_class = "pill pill-good" if any(k in (t.get("license") or "") for k in ("MIT", "Apache")) else "pill"
        rows_html.append(
            f"""            <tr>
              <th scope="row">{esc(t["name"])}</th>
              <td class="stars">★ {esc(format_stars(int(t.get("stars", 0))))}</td>
              <td><span class="score">{esc(t.get("score", "—"))}</span> <span class="trend">{esc(t.get("trend", ""))}</span></td>
              <td><span class="{lic_class}">{esc(t.get("license", "Open Source"))}</span></td>
              <td class="replaces">{esc(t.get("replaces", "—"))}</td>
              <td class="note-cell">{esc(t.get("note", ""))}</td>
              <td>
                <div class="links-cell">
                  <a href="{esc(t.get("url", "#"))}" target="_blank" rel="noopener noreferrer" data-track-event="click-compare-tool-{esc(t['name'].lower().replace(' ', '-'))}-site" data-track-title="Compare Tool Site: {esc(t['name'])}">Site ↗</a>
                  <a href="{esc(t.get("github_url", "#"))}" target="_blank" rel="noopener noreferrer" data-track-event="click-compare-tool-{esc(t['name'].lower().replace(' ', '-'))}-github" data-track-title="Compare Tool GitHub: {esc(t['name'])}">GitHub</a>
                </div>
              </td>
            </tr>"""
        )

    verdicts_html = "\n".join(
        f"""        <article class="panel">
          <h3>{esc(heading)}</h3>
          <p>{esc(body)}</p>
        </article>"""
        for heading, body in comp["verdicts"]
    )

    gotchas_html = "\n".join(f"        <li>{esc(item)}</li>" for item in comp["gotchas"])

    faqs_html = "\n".join(
        f"""        <details class="faq-item">
          <summary>{esc(q)}</summary>
          <p>{esc(a)}</p>
        </details>"""
        for q, a in comp["faqs"]
    )

    related_cards = []
    for other in COMPARISONS:
        if other["slug"] == comp["slug"]:
            continue
        related_cards.append(
            f"""        <article class="card compare-card">
          <span class="panel-eyebrow">{esc(other["eyebrow"])}</span>
          <h3><a class="card-link" href="{esc(other["slug"])}.html">{esc(other["short_title"])}</a></h3>
          <p>{esc(other["summary"])}</p>
        </article>"""
        )

    json_ld = json.dumps(
        {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "AI Radar Hub", "item": f"{site_url}/"},
                        {"@type": "ListItem", "position": 2, "name": "Comparisons", "item": f"{site_url}/compare/"},
                        {"@type": "ListItem", "position": 3, "name": comp["short_title"], "item": page_url},
                    ],
                },
                {
                    "@type": "FAQPage",
                    "mainEntity": [
                        {
                            "@type": "Question",
                            "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a},
                        }
                        for q, a in comp["faqs"]
                    ],
                },
            ],
        },
        ensure_ascii=False,
    )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <title>{esc(comp["title"])} — AI Radar Hub</title>
  <meta name="description" content="{esc(comp["meta_description"])}">
  <link rel="canonical" href="{esc(page_url)}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="{esc(page_url)}">
  <meta property="og:title" content="{esc(comp["title"])}">
  <meta property="og:description" content="{esc(comp["meta_description"])}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="stylesheet" href="../styles.css">
  <script type="application/ld+json">{json_ld}</script>
{analytics_snippet(config)}
</head>
<body>
  <header class="site-header">
    <div class="container header-inner">
      <div class="brand">
        <span class="brand-mark" aria-hidden="true">◎</span>
        <div>
          <a class="brand-home" href="../">AI Radar Hub</a>
          <p class="subtitle">Self-hosted AI, local LLM &amp; automation comparisons — live GitHub stats.</p>
        </div>
      </div>
      <div class="header-meta">
        <a class="nav-link" href="../">Leaderboard</a>
        <a class="nav-link" href="./">All Comparisons</a>
        <span class="badge">Snapshot: {esc(updated)}</span>
      </div>
    </div>
  </header>

  <main class="container">
    <nav class="breadcrumb" aria-label="Breadcrumbs">
      <ol>
        <li><a href="../">AI Radar Hub</a></li>
        <li><a href="./">Comparisons</a></li>
        <li><a href="{esc(comp["slug"])}.html" aria-current="page">{esc(comp["short_title"])}</a></li>
      </ol>
    </nav>

    <section class="intro-card">
      <span class="panel-eyebrow">{esc(comp["eyebrow"])}</span>
      <h1 class="page-h1">{esc(comp["title"])}</h1>
      <p class="intro-note">{esc(comp["summary"])}</p>
      <p class="meta-line">Metrics refreshed weekly from the GitHub API · Snapshot dated <strong>{esc(updated)}</strong>.</p>
    </section>

    <section class="content-section" aria-labelledby="verdict-heading">
      <h2 id="verdict-heading">Quick Verdict: Which One Fits Your Stack?</h2>
      <div class="verdict-grid">
{verdicts_html}
      </div>
    </section>

    <section class="table-section compare-table-section" aria-labelledby="matrix-caption">
      <div tabindex="0" role="region" aria-labelledby="matrix-caption" class="table-wrapper">
        <table class="compare-table">
          <caption id="matrix-caption">{esc(comp["short_title"])} — Live Metrics &amp; License Snapshot ({esc(updated)})</caption>
          <thead>
            <tr>
              <th scope="col">Tool</th>
              <th scope="col">GitHub Stars</th>
              <th scope="col">Momentum</th>
              <th scope="col">License</th>
              <th scope="col">Replaces</th>
              <th scope="col">Best Strength</th>
              <th scope="col">Links</th>
            </tr>
          </thead>
          <tbody>
{chr(10).join(rows_html)}
          </tbody>
        </table>
      </div>
    </section>

    <section class="content-section" aria-labelledby="gotchas-heading">
      <div class="panel">
        <h2 id="gotchas-heading">Production Gotchas &amp; License Trade-Offs</h2>
        <ul class="gotcha-list">
{gotchas_html}
        </ul>
      </div>
    </section>

    <section class="content-section" aria-labelledby="faq-heading">
      <h2 id="faq-heading">Frequently Asked Questions</h2>
      <div class="faq-list">
{faqs_html}
      </div>
    </section>

{hosting_section_html(config, comp["slug"])}

    <section class="cta-grid" aria-label="Starter pack and sponsorship">
      <article class="panel panel-featured">
        <span class="panel-eyebrow">Builder Bundle · Zero Fluff</span>
        <h2>{esc(config.get("gumroadTitle", "Self-Hosted AI & Automation Starter Pack ($9)"))}</h2>
        <p>{esc(config.get("gumroadDescription", ""))}</p>
        <a class="button-primary" href="{esc(gumroad_url)}" target="_blank" rel="noopener noreferrer" data-track-event="click-gumroad-compare-{esc(comp['slug'])}" data-track-title="Gumroad CTA from {esc(comp['short_title'])}">{esc(config.get("gumroadCta", "Get the $9 Starter Pack →"))}</a>
      </article>

      <article class="panel">
        <span class="panel-eyebrow">{esc(sponsor.get("eyebrow", "Transparent Sponsorship"))}</span>
        <h2>Want your self-hosted tool featured here?</h2>
        <p>Sponsor this comparison guide series starting at <strong>$79 / mo</strong>, or book the homepage leaderboard top row at <strong>$49 / mo</strong>. Clear Sponsored badge, zero tracking scripts.</p>
        <a class="button-secondary" href="{esc(sponsor.get("bookUrl", config.get("submitUrl", "#")))}" target="_blank" rel="noopener noreferrer" data-track-event="click-sponsor-compare-{esc(comp['slug'])}" data-track-title="Sponsor CTA from {esc(comp['short_title'])}">{esc(sponsor.get("bookCta", "Book a Sponsor Slot →"))}</a>
      </article>
    </section>

    <section class="content-section" aria-labelledby="related-heading">
      <h2 id="related-heading">More Self-Hosted AI Comparisons</h2>
      <div class="compare-grid">
{chr(10).join(related_cards[:3])}
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="container footer-inner">
      <p>AI Radar Hub · Weekly GitHub-tracked open-source AI directory.</p>
      <p><a href="../">← Back to Full 24-Tool Leaderboard</a></p>
    </div>
  </footer>

{inline_tracker_script()}
</body>
</html>
"""


def render_compare_index(updated: str, config: dict) -> str:
    site_url = config.get("siteUrl", "https://tianguozhiwen.github.io/ai-radar-hub/").rstrip("/")
    page_url = f"{site_url}/compare/"

    cards_html = "\n".join(
        f"""        <article class="card compare-card">
          <span class="panel-eyebrow">{esc(c["eyebrow"])}</span>
          <h2><a class="card-link" href="{esc(c["slug"])}.html">{esc(c["short_title"])}</a></h2>
          <p>{esc(c["summary"])}</p>
        </article>"""
        for c in COMPARISONS
    )

    json_ld = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "AI Radar Hub", "item": f"{site_url}/"},
                {"@type": "ListItem", "position": 2, "name": "Comparisons", "item": page_url},
            ],
        },
        ensure_ascii=False,
    )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <title>Self-Hosted AI Tool Comparisons (2026) — AI Radar Hub</title>
  <meta name="description" content="Side-by-side self-hosted AI comparisons covering n8n vs Activepieces vs Windmill, Ollama vs llama.cpp vs vLLM, Dify vs RAGFlow vs AnythingLLM, and more.">
  <link rel="canonical" href="{esc(page_url)}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{esc(page_url)}">
  <meta property="og:title" content="Self-Hosted AI Tool Comparisons — AI Radar Hub">
  <meta property="og:description" content="Live GitHub-backed comparison guides for self-hosted workflow automation, local LLMs, RAG stacks, web scraping, backends, and VS Code AI agents.">
  <link rel="stylesheet" href="../styles.css">
  <script type="application/ld+json">{json_ld}</script>
{analytics_snippet(config)}
</head>
<body>
  <header class="site-header">
    <div class="container header-inner">
      <div class="brand">
        <span class="brand-mark" aria-hidden="true">◎</span>
        <div>
          <a class="brand-home" href="../">AI Radar Hub</a>
          <p class="subtitle">Side-by-side open-source AI &amp; automation comparison guides.</p>
        </div>
      </div>
      <div class="header-meta">
        <a class="nav-link" href="../">← Full Leaderboard</a>
        <span class="badge">Updated: {esc(updated)}</span>
      </div>
    </div>
  </header>

  <main class="container">
    <nav class="breadcrumb" aria-label="Breadcrumbs">
      <ol>
        <li><a href="../">AI Radar Hub</a></li>
        <li><a href="./" aria-current="page">Comparisons</a></li>
      </ol>
    </nav>

    <section class="intro-card">
      <span class="panel-eyebrow">Decision Guides · Weekly GitHub Metrics</span>
      <h1 class="page-h1">Self-Hosted AI &amp; Automation Comparisons</h1>
      <p class="intro-note">Every guide pairs live GitHub star snapshots with open-source license notes, real Docker/VPS trade-offs, and SaaS savings.</p>
    </section>

    <section class="content-section" aria-label="All comparison guides">
      <div class="compare-grid">
{cards_html}
      </div>
    </section>

{hosting_section_html(config, "compare-index")}
  </main>

  <footer class="site-footer">
    <div class="container footer-inner">
      <p>AI Radar Hub · Open static directory updated weekly from live GitHub metrics.</p>
      <p><a href="../">Back to Leaderboard</a></p>
    </div>
  </footer>

{inline_tracker_script()}
</body>
</html>
"""


def write_sitemap(site_url: str, updated: str) -> None:
    base = site_url.rstrip("/")
    urls = [
        (f"{base}/", "1.0"),
        (f"{base}/compare/", "0.9"),
    ]
    for c in COMPARISONS:
        urls.append((f"{base}/compare/{c['slug']}.html", "0.8"))

    entries = "\n".join(
        f"""  <url>
    <loc>{esc(loc)}</loc>
    <lastmod>{esc(updated)}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>{prio}</priority>
  </url>"""
        for loc, prio in urls
    )
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{entries}
</urlset>
"""
    SITEMAP_PATH.write_text(xml, encoding="utf-8")


def main() -> int:
    tools_payload = json.loads(TOOLS_PATH.read_text(encoding="utf-8"))
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

    updated = tools_payload.get("updated") or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    tools_by_repo = {t["repo"]: t for t in tools_payload.get("tools", []) if t.get("repo")}

    COMPARE_DIR.mkdir(parents=True, exist_ok=True)
    (COMPARE_DIR / "index.html").write_text(render_compare_index(updated, config), encoding="utf-8")

    for comp in COMPARISONS:
        out_path = COMPARE_DIR / f"{comp['slug']}.html"
        out_path.write_text(render_comparison_page(comp, tools_by_repo, updated, config), encoding="utf-8")

    write_sitemap(config.get("siteUrl", "https://tianguozhiwen.github.io/ai-radar-hub/"), updated)
    print(f"Generated {len(COMPARISONS)} comparison pages + compare/index.html + sitemap.xml (snapshot {updated})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
