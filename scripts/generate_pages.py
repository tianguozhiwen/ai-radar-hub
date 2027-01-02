#!/usr/bin/env python3
"""Generate static long-tail SEO comparison & alternatives pages and update sitemap.xml.

Reads:
  - data/tools.json
  - data/site-config.json

Writes:
  - compare/index.html
  - compare/<slug>.html (6 curated comparison pages)
  - alternatives/index.html
  - alternatives/<slug>.html (8 high-intent SaaS alternative pages)
  - checklist/index.html (free 7-fix sample page converting to full $9 Starter Pack)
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
ALT_DIR = ROOT / "alternatives"
CHECKLIST_DIR = ROOT / "checklist"
SITEMAP_PATH = ROOT / "sitemap.xml"


COMPARISONS = [
    {
        "slug": "n8n-vs-activepieces-vs-windmill",
        "short_title": "n8n vs Activepieces vs Windmill",
        "title": "n8n vs Activepieces vs Windmill (2027): Best Self-Hosted Zapier Alternative?",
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
        "title": "Ollama vs llama.cpp vs vLLM (2027): Which Local LLM Runner Should You Self-Host?",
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
        "title": "Dify vs RAGFlow vs AnythingLLM (2027): Best Self-Hosted RAG & AI App Stack?",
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
        "title": "Firecrawl vs Crawl4AI vs Playwright (2027): Open-Source AI Web Scraping Compared",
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
        "title": "Supabase vs PocketBase vs NocoDB (2027): Self-Hosted Firebase & Airtable Alternatives",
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
        "title": "Cline vs Roo Code (2027): Best Open-Source AI Coding Agent for VS Code?",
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


ALTERNATIVES = [
    {
        "slug": "zapier-alternatives",
        "short_title": "Zapier & Make Alternatives",
        "saas_name": "Zapier & Make",
        "savings": "$29–$99/mo",
        "title": "Best Open-Source Zapier & Make Alternatives (2027) — Self-Hosted",
        "meta_description": "Replace per-task Zapier and Make bills with self-hosted open-source workflow automation: compare n8n, Activepieces, and Windmill by GitHub stars and license.",
        "eyebrow": "Workflow Automation · Replaces Zapier & Make ($29–$99/mo)",
        "summary": "Stop paying per task execution. These three self-hosted workflow engines let you run unlimited webhooks, AI Agent chains, and cron jobs on a $5 VPS.",
        "repos": ["n8n-io/n8n", "activepieces/activepieces", "windmill-labs/windmill"],
        "related_compare": "n8n-vs-activepieces-vs-windmill",
        "pick_tips": [
            ("Best overall replacement", "n8n has 400+ built-in connectors, visual AI Agent nodes, and huge community template libraries."),
            ("Most permissive license", "Activepieces core is MIT-licensed and TypeScript-first if you need zero fair-code restrictions."),
            ("Best for engineering teams", "Windmill turns real Python, TypeScript, Go, or Bash scripts into scheduled workflows and internal UIs."),
        ],
        "faqs": [
            (
                "How much can you save by switching from Zapier to self-hosted n8n?",
                "Teams running 10k–50k tasks/month routinely drop $50–$200/mo Zapier plans down to a single €4–€8/mo Hetzner or DigitalOcean VPS with unlimited executions.",
            ),
            (
                "Are webhooks reliable on a self-hosted VPS?",
                "Yes, as long as you run behind Caddy or Nginx with HTTPS, configure WEBHOOK_URL and N8N_PROXY_HOPS=1, and skip Cloudflare Bot Fight Mode on /webhook/ paths.",
            ),
        ],
    },
    {
        "slug": "chatgpt-alternatives",
        "short_title": "ChatGPT Plus & Team Alternatives",
        "saas_name": "ChatGPT Plus / Team",
        "savings": "$20–$30/seat/mo",
        "title": "Best Self-Hosted ChatGPT Alternatives (2027) — Private & Open Source",
        "meta_description": "Replace $20–$30/seat ChatGPT subscriptions with private self-hosted AI interfaces: Open WebUI, AnythingLLM, Ollama, and Dify compared live.",
        "eyebrow": "Private AI Workspace · Replaces ChatGPT Plus & Team ($20–$30/seat/mo)",
        "summary": "Keep internal PDFs, prompts, and client conversations off third-party SaaS clouds using self-hosted chat UIs connected to local Ollama models or BYOK APIs.",
        "repos": ["open-webui/open-webui", "Mintplex-Labs/anything-llm", "ollama/ollama", "langgenius/dify"],
        "related_compare": "dify-vs-ragflow-vs-anythingllm",
        "pick_tips": [
            ("Closest to ChatGPT UI", "Open WebUI gives teams multi-user auth, web search, voice, and built-in document RAG out of the box."),
            ("Fastest local PDF chat", "AnythingLLM runs as a desktop app or single Docker container with MIT licensing and minimal RAM."),
            ("Best for building internal apps", "Dify turns private prompts and knowledge bases into shareable web apps and OpenAI-compatible APIs."),
        ],
        "faqs": [
            (
                "Can I connect Open WebUI or AnythingLLM to both local and cloud models?",
                "Yes. You can run private models locally via Ollama and simultaneously add OpenRouter, Anthropic, or Gemini API keys for heavier reasoning tasks.",
            ),
            (
                "Why do my Open WebUI logins expire after restarting Docker?",
                "Set a persistent WEBUI_SECRET_KEY in your Docker Compose environment so container updates do not regenerate the signing secret and invalidate sessions.",
            ),
        ],
    },
    {
        "slug": "pinecone-alternatives",
        "short_title": "Pinecone & Vector DB Alternatives",
        "saas_name": "Pinecone",
        "savings": "$70+/mo",
        "title": "Best Open-Source Pinecone Alternatives for Self-Hosted RAG (2027)",
        "meta_description": "Compare self-hosted vector search and RAG backends that replace Pinecone: Qdrant, Supabase (pgvector), and RAGFlow with live GitHub metrics.",
        "eyebrow": "Vector Search & RAG · Replaces Pinecone ($70+/mo)",
        "summary": "Store embeddings locally with full payload filtering, predictable disk usage, and zero managed vector-database markup.",
        "repos": ["qdrant/qdrant", "supabase/supabase", "infiniflow/ragflow"],
        "related_compare": "dify-vs-ragflow-vs-anythingllm",
        "pick_tips": [
            ("Dedicated vector engine", "Qdrant is written in Rust with fast filtering, quantization, and straightforward single-container Docker hosting."),
            ("Already using Postgres", "Supabase ships Postgres + pgvector together with Auth and Storage so you avoid managing a second database."),
            ("End-to-end document parsing", "RAGFlow bundles visual PDF layout parsing, table extraction, chunk inspection, and grounded citations."),
        ],
        "faqs": [
            (
                "Should I bind Qdrant port 6333 to 0.0.0.0 on a VPS?",
                "No. Docker port bindings bypass common UFW rules. Always bind to 127.0.0.1:6333:6333 (or keep it on an internal Compose network only) and enable QDRANT__SERVICE__API_KEY.",
            ),
            (
                "What happens if I switch embedding models later?",
                "Different models output different vector dimensions (e.g. 768 vs 1536). Always recreate your collection and re-embed documents when changing embedding models.",
            ),
        ],
    },
    {
        "slug": "airtable-alternatives",
        "short_title": "Airtable & Firebase Alternatives",
        "saas_name": "Airtable & Firebase",
        "savings": "$20–$50/mo",
        "title": "Best Self-Hosted Airtable & Firebase Alternatives (2027)",
        "meta_description": "Replace per-seat Airtable and Firebase lock-in with self-hosted NocoDB, Supabase, and PocketBase. Compare licenses, RAM footprint, and GitHub stars.",
        "eyebrow": "Backend & Database UI · Replaces Airtable & Firebase ($20–$50/mo)",
        "summary": "Own your application data and spreadsheet automation backends with open-source Postgres and SQLite platforms you can deploy anywhere.",
        "repos": ["nocodb/nocodb", "supabase/supabase", "pocketbase/pocketbase"],
        "related_compare": "supabase-vs-pocketbase-vs-nocodb",
        "pick_tips": [
            ("Airtable-style spreadsheet UI", "NocoDB puts a fast spreadsheet, views, and REST API directly on top of Postgres or SQLite."),
            ("Full Postgres platform", "Supabase replaces Firebase with Postgres, pgvector, Auth, Storage, and Realtime in one self-hosted stack."),
            ("Ultra-lightweight backend", "PocketBase packs SQLite, Auth, realtime, and an admin UI into one Go binary running on a $4 VPS."),
        ],
        "faqs": [
            (
                "Can NocoDB sit on top of an existing Supabase database?",
                "Yes. Connect NocoDB to your Supabase Postgres connection string so non-technical teammates can edit tables visually while apps use SQL/APIs.",
            ),
            (
                "How do I safely back up PocketBase SQLite in production?",
                "Enable SQLite WAL mode and schedule automated snapshot backups (or Litestream continuous replication) to S3/Cloudflare R2.",
            ),
        ],
    },
    {
        "slug": "cursor-alternatives",
        "short_title": "Cursor & Paid IDE Agent Alternatives",
        "saas_name": "Cursor / Paid IDE Agents",
        "savings": "$20+/mo",
        "title": "Best Open-Source Cursor Alternatives for VS Code (2027)",
        "meta_description": "Compare Apache-2.0 open-source AI coding agents that replace Cursor subscriptions: Cline and Roo Code paired with BYOK APIs or local Ollama.",
        "eyebrow": "AI Coding · Replaces Paid IDE Subscriptions ($20+/mo)",
        "summary": "Keep your existing VS Code setup, bring your own API keys (or local Ollama models), and stay under clean Apache-2.0 licensing with full MCP tool support.",
        "repos": ["cline/cline", "RooCodeInc/Roo-Code", "ollama/ollama"],
        "related_compare": "cline-vs-roo-code",
        "pick_tips": [
            ("Streamlined upstream agent", "Cline delivers Plan/Act workflows, terminal + browser verification, and rock-solid MCP integration."),
            ("Power-user custom modes", "Roo Code adds customizable per-task modes (Architect, Code, Debug) with different model assignments per mode."),
            ("Zero API bill option", "Pair either extension with Ollama (and at least 32k context) or LiteLLM for strict budget caps."),
        ],
        "faqs": [
            (
                "Do Cline and Roo Code really have zero subscription fee?",
                "Yes, both extensions are Apache-2.0 open source. You only pay the exact token cost of your chosen API provider (or $0 running local models).",
            ),
            (
                "What context window do coding agents need on local Ollama?",
                "Coding agents send large diffs and tool schemas, so set OLLAMA_CONTEXT_LENGTH=32768 (with Flash Attention + q8_0 KV cache if VRAM is tight).",
            ),
        ],
    },
    {
        "slug": "apify-alternatives",
        "short_title": "Apify & Scraping SaaS Alternatives",
        "saas_name": "Apify & Diffbot",
        "savings": "$39–$49+/mo",
        "title": "Best Open-Source Apify & Web Scraping Alternatives for AI (2027)",
        "meta_description": "Turn websites into clean LLM Markdown and automate browser workflows without paying Apify or Diffbot markups: Firecrawl, Crawl4AI, Playwright, and Browser Use.",
        "eyebrow": "Data & Scraping · Replaces Apify & Diffbot ($39–$49+/mo)",
        "summary": "Feed clean Markdown into your RAG pipelines or run autonomous browser agents directly inside Docker without expensive per-page scraping credits.",
        "repos": ["mendableai/firecrawl", "unclecode/crawl4ai", "microsoft/playwright", "browser-use/browser-use"],
        "related_compare": "firecrawl-vs-crawl4ai-vs-playwright",
        "pick_tips": [
            ("Turnkey LLM Markdown API", "Firecrawl exposes a ready-made HTTP API that crawls sites into clean Markdown and structured JSON."),
            ("Python-native & Apache-2.0", "Crawl4AI is fast, async, and ideal for custom RAG ingestion pipelines without AGPL obligations."),
            ("Autonomous browser tasks", "Browser Use connects LLMs straight to Playwright so agents can click, fill forms, and extract live data."),
        ],
        "faqs": [
            (
                "Why does headless Chromium crash randomly inside Docker?",
                "Default container /dev/shm is only 64 MB. Add `shm_size: 2gb` to your Compose service and cap concurrent browser contexts.",
            ),
            (
                "Which open-source AI scraper has the most permissive license?",
                "Crawl4AI and Playwright are both Apache-2.0, while Browser Use is MIT. Firecrawl is AGPL-3.0.",
            ),
        ],
    },
    {
        "slug": "vercel-heroku-alternatives",
        "short_title": "Heroku, Render & Vercel Alternatives",
        "saas_name": "Heroku / Render / Vercel",
        "savings": "$20–$80/mo",
        "title": "Best Self-Hosted Heroku, Render & Vercel Alternatives (2027)",
        "meta_description": "Deploy Docker Compose stacks, static sites, Postgres, and automatic HTTPS on any $5 VPS using Coolify, PocketBase, and Supabase.",
        "eyebrow": "Self-Host PaaS · Replaces Heroku, Render & Vercel ($20–$80/mo)",
        "summary": "Stop paying per-service PaaS markups as your side projects grow. One clean VPS can host dozens of containers, databases, and SSL certs for a flat monthly bill.",
        "repos": ["coollabsio/coolify", "pocketbase/pocketbase", "supabase/supabase"],
        "related_compare": "supabase-vs-pocketbase-vs-nocodb",
        "pick_tips": [
            ("Drop-in self-hosted PaaS", "Coolify gives you push-to-deploy Git builds, Docker Compose templates, and auto Let's Encrypt SSL on any VPS."),
            ("Tiny all-in-one backend", "Deploy PocketBase inside Coolify when you want Auth + SQLite + Admin UI with under 50 MB RAM idle."),
            ("Full production data stack", "Run self-hosted Supabase when you outgrow SQLite and need Postgres, pgvector, and row-level security."),
        ],
        "faqs": [
            (
                "How much RAM should my VPS have for Coolify + a few AI apps?",
                "Start with 2 vCPU / 4 GB RAM for Coolify + lightweight services like n8n and PocketBase. Budget 8 GB+ RAM if you also deploy Dify, RAGFlow, or Supabase.",
            ),
            (
                "Can Coolify manage static sites and webhooks alongside Docker Compose?",
                "Yes—Coolify handles static builds, Node/Python apps, Docker Compose stacks, databases, and automated Traefik HTTPS routing from one UI.",
            ),
        ],
    },
    {
        "slug": "openai-api-alternatives",
        "short_title": "OpenAI API & AI Gateway Alternatives",
        "saas_name": "OpenAI API & Paid Gateways",
        "savings": "$20–$200+/mo",
        "title": "Best Self-Hosted OpenAI API & LLM Gateway Alternatives (2027)",
        "meta_description": "Cut inference bills with self-hosted OpenAI-compatible engines and gateways: Ollama, vLLM, llama.cpp, and LiteLLM compared with live GitHub stats.",
        "eyebrow": "Local Inference & Routing · Replaces Cloud LLM APIs ($20–$200+/mo)",
        "summary": "Run open-weights models locally behind OpenAI-compatible `/v1` endpoints—or unify 100+ providers behind LiteLLM with hard monthly budget caps.",
        "repos": ["ollama/ollama", "vllm-project/vllm", "ggml-org/llama.cpp", "BerriAI/litellm"],
        "related_compare": "ollama-vs-llamacpp-vs-vllm",
        "pick_tips": [
            ("Easiest local /v1 endpoint", "Ollama runs anywhere (Mac, Linux, Docker GPU) with one-command model pulls and instant REST APIs."),
            ("High-concurrency GPU serving", "vLLM maximizes NVIDIA GPU throughput with PagedAttention and continuous batching for multi-user apps."),
            ("Unified API gateway", "LiteLLM puts one OpenAI-compatible proxy in front of local + cloud models with fallbacks and spend tracking."),
        ],
        "faqs": [
            (
                "Why do clients fail when switching between Ollama native and /v1 endpoints?",
                "Native Ollama apps expect `http://ollama:11434` while OpenAI SDKs require `http://ollama:11434/v1` plus a dummy API key. Remember `/v1` cannot override `num_ctx` per request—configure `OLLAMA_CONTEXT_LENGTH` on the server.",
            ),
            (
                "When should I add LiteLLM in front of my AI stack?",
                "Add LiteLLM once multiple tools (n8n, Dify, Cline) share API keys and you need automatic provider fallbacks, unified logging, or hard budget caps.",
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
        <a class="nav-link" href="./">Comparisons</a>
        <a class="nav-link" href="../alternatives/">Alternatives</a>
        <a class="nav-link" href="../checklist/">Free Checklist</a>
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

    <section class="cta-grid" aria-label="Starter pack and free checklist">
      <article class="panel panel-featured">
        <span class="panel-eyebrow">Builder Bundle · One-Time $9</span>
        <h2>{esc(config.get("gumroadTitle", "Self-Hosted AI & Automation Starter Pack ($9)"))}</h2>
        <p>{esc(config.get("gumroadDescription", ""))}</p>
        <div class="panel-actions">
          <a class="button-primary" href="{esc(gumroad_url)}" target="_blank" rel="noopener noreferrer" data-track-event="click-gumroad-compare-{esc(comp['slug'])}" data-track-title="Gumroad CTA from {esc(comp['short_title'])}">{esc(config.get("gumroadCta", "Get the $9 Starter Pack →"))}</a>
          <a class="button-secondary" href="../checklist/" data-track-event="click-checklist-compare-{esc(comp['slug'])}" data-track-title="Free Checklist from {esc(comp['short_title'])}">Free 7-Fix Sample →</a>
        </div>
      </article>

      <article class="panel">
        <span class="panel-eyebrow">{esc(sponsor.get("eyebrow", "Open Directory · Community Maintained"))}</span>
        <h2>Suggest a tool or partner with us</h2>
        <p>{esc(sponsor.get("description", "Know a self-hosted AI repo missing here? Open a quick issue or inquire privately about sponsoring future guides."))}</p>
        <div class="panel-actions">
          <a class="button-secondary" href="{esc(config.get("submitUrl", "#"))}" target="_blank" rel="noopener noreferrer" data-track-event="click-submit-compare-{esc(comp['slug'])}" data-track-title="Submit CTA from {esc(comp['short_title'])}">Submit a Free Tool</a>
          <a class="button-secondary" href="{esc(sponsor.get("bookUrl", config.get("submitUrl", "#")))}" target="_blank" rel="noopener noreferrer" data-track-event="click-sponsor-compare-{esc(comp['slug'])}" data-track-title="Sponsor CTA from {esc(comp['short_title'])}">{esc(sponsor.get("bookCta", "Inquire About Sponsoring"))}</a>
        </div>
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
  <title>Self-Hosted AI Tool Comparisons (2027) — AI Radar Hub</title>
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
        <a class="nav-link" href="../alternatives/">Alternatives</a>
        <a class="nav-link" href="../checklist/">Free Checklist</a>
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


def render_alternative_page(alt: dict, tools_by_repo: dict[str, dict], updated: str, config: dict) -> str:
    site_url = config.get("siteUrl", "https://tianguozhiwen.github.io/ai-radar-hub/").rstrip("/")
    page_url = f"{site_url}/alternatives/{alt['slug']}.html"
    gumroad_url = append_utm(
        config.get("gumroadUrl", "https://tianguo6.gumroad.com/l/self-hosted-ai-starter-pack"),
        f"utm_source=ai-radar-hub&utm_medium=alt-{alt['slug']}&utm_campaign=starter-pack",
    )
    sponsor = config.get("sponsorship") or {}

    matched_tools = [tools_by_repo[r] for r in alt["repos"] if r in tools_by_repo]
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
                  <a href="{esc(t.get("url", "#"))}" target="_blank" rel="noopener noreferrer" data-track-event="click-alt-tool-{esc(t['name'].lower().replace(' ', '-'))}-site" data-track-title="Alt Tool Site: {esc(t['name'])}">Site ↗</a>
                  <a href="{esc(t.get("github_url", "#"))}" target="_blank" rel="noopener noreferrer" data-track-event="click-alt-tool-{esc(t['name'].lower().replace(' ', '-'))}-github" data-track-title="Alt Tool GitHub: {esc(t['name'])}">GitHub</a>
                </div>
              </td>
            </tr>"""
        )

    tips_html = "\n".join(
        f"""        <article class="panel">
          <h3>{esc(heading)}</h3>
          <p>{esc(body)}</p>
        </article>"""
        for heading, body in alt["pick_tips"]
    )

    faqs_html = "\n".join(
        f"""        <details class="faq-item">
          <summary>{esc(q)}</summary>
          <p>{esc(a)}</p>
        </details>"""
        for q, a in alt["faqs"]
    )

    rel_comp = next((c for c in COMPARISONS if c["slug"] == alt.get("related_compare")), None)
    rel_comp_html = ""
    if rel_comp:
        rel_comp_html = f"""    <section class="content-section">
      <div class="panel">
        <span class="panel-eyebrow">Deep Dive Comparison</span>
        <h2>Need a head-to-head breakdown?</h2>
        <p>{esc(rel_comp["summary"])}</p>
        <a class="button-secondary" href="../compare/{esc(rel_comp['slug'])}.html">Read {esc(rel_comp["short_title"])} →</a>
      </div>
    </section>"""

    other_alts = [a for a in ALTERNATIVES if a["slug"] != alt["slug"]][:3]
    other_cards = "\n".join(
        f"""        <article class="card compare-card">
          <span class="panel-eyebrow">Replaces {esc(o["saas_name"])}</span>
          <h3><a class="card-link" href="{esc(o["slug"])}.html">{esc(o["short_title"])}</a></h3>
          <p>{esc(o["summary"])}</p>
        </article>"""
        for o in other_alts
    )

    json_ld = json.dumps(
        {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "AI Radar Hub", "item": f"{site_url}/"},
                        {"@type": "ListItem", "position": 2, "name": "Alternatives", "item": f"{site_url}/alternatives/"},
                        {"@type": "ListItem", "position": 3, "name": alt["short_title"], "item": page_url},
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
                        for q, a in alt["faqs"]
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
  <title>{esc(alt["title"])} — AI Radar Hub</title>
  <meta name="description" content="{esc(alt["meta_description"])}">
  <link rel="canonical" href="{esc(page_url)}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="{esc(page_url)}">
  <meta property="og:title" content="{esc(alt["title"])}">
  <meta property="og:description" content="{esc(alt["meta_description"])}">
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
          <p class="subtitle">Open-source replacements for paid AI &amp; automation SaaS — live GitHub stats.</p>
        </div>
      </div>
      <div class="header-meta">
        <a class="nav-link" href="../">Leaderboard</a>
        <a class="nav-link" href="../compare/">Comparisons</a>
        <a class="nav-link" href="./">Alternatives</a>
        <a class="nav-link" href="../checklist/">Free Checklist</a>
        <span class="badge">Snapshot: {esc(updated)}</span>
      </div>
    </div>
  </header>

  <main class="container">
    <nav class="breadcrumb" aria-label="Breadcrumbs">
      <ol>
        <li><a href="../">AI Radar Hub</a></li>
        <li><a href="./">Alternatives</a></li>
        <li><a href="{esc(alt["slug"])}.html" aria-current="page">{esc(alt["short_title"])}</a></li>
      </ol>
    </nav>

    <section class="intro-card">
      <span class="panel-eyebrow">{esc(alt["eyebrow"])}</span>
      <h1 class="page-h1">{esc(alt["title"])}</h1>
      <p class="intro-note">{esc(alt["summary"])}</p>
      <p class="meta-line">Typical SaaS cost replaced: <strong>{esc(alt["savings"])}</strong> · GitHub snapshot dated <strong>{esc(updated)}</strong>.</p>
    </section>

    <section class="table-section compare-table-section" aria-labelledby="alt-matrix-caption">
      <div tabindex="0" role="region" aria-labelledby="alt-matrix-caption" class="table-wrapper">
        <table class="compare-table">
          <caption id="alt-matrix-caption">Top Open-Source {esc(alt["saas_name"])} Alternatives ({esc(updated)})</caption>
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

    <section class="content-section" aria-labelledby="picks-heading">
      <h2 id="picks-heading">How to Choose the Right {esc(alt["saas_name"])} Replacement</h2>
      <div class="verdict-grid">
{tips_html}
      </div>
    </section>

{rel_comp_html}

    <section class="content-section" aria-labelledby="faq-heading">
      <h2 id="faq-heading">Frequently Asked Questions</h2>
      <div class="faq-list">
{faqs_html}
      </div>
    </section>

{hosting_section_html(config, f"alt-{alt['slug']}")}

    <section class="cta-grid" aria-label="Starter pack and free checklist">
      <article class="panel panel-featured">
        <span class="panel-eyebrow">Builder Bundle · One-Time $9</span>
        <h2>{esc(config.get("gumroadTitle", "Self-Hosted AI & Automation Starter Pack ($9)"))}</h2>
        <p>{esc(config.get("gumroadDescription", ""))}</p>
        <div class="panel-actions">
          <a class="button-primary" href="{esc(gumroad_url)}" target="_blank" rel="noopener noreferrer" data-track-event="click-gumroad-alt-{esc(alt['slug'])}" data-track-title="Gumroad CTA from {esc(alt['short_title'])}">{esc(config.get("gumroadCta", "Get the $9 Starter Pack →"))}</a>
          <a class="button-secondary" href="../checklist/" data-track-event="click-checklist-alt-{esc(alt['slug'])}" data-track-title="Free Checklist from {esc(alt['short_title'])}">Free 7-Fix Sample →</a>
        </div>
      </article>

      <article class="panel">
        <span class="panel-eyebrow">{esc(sponsor.get("eyebrow", "Open Directory · Community Maintained"))}</span>
        <h2>Building a better {esc(alt["saas_name"])} alternative?</h2>
        <p>Submit your open-source repo for free, or inquire privately about sponsoring future comparison guides and starter stacks.</p>
        <div class="panel-actions">
          <a class="button-secondary" href="{esc(config.get("submitUrl", "#"))}" target="_blank" rel="noopener noreferrer" data-track-event="click-submit-alt-{esc(alt['slug'])}" data-track-title="Submit CTA from {esc(alt['short_title'])}">Submit a Free Tool</a>
          <a class="button-secondary" href="{esc(sponsor.get("bookUrl", config.get("submitUrl", "#")))}" target="_blank" rel="noopener noreferrer" data-track-event="click-sponsor-alt-{esc(alt['slug'])}" data-track-title="Sponsor CTA from {esc(alt['short_title'])}">{esc(sponsor.get("bookCta", "Inquire About Sponsoring"))}</a>
        </div>
      </article>
    </section>

    <section class="content-section" aria-labelledby="more-alts-heading">
      <h2 id="more-alts-heading">More Open-Source SaaS Alternatives</h2>
      <div class="compare-grid">
{other_cards}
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


def render_alternatives_index(updated: str, config: dict) -> str:
    site_url = config.get("siteUrl", "https://tianguozhiwen.github.io/ai-radar-hub/").rstrip("/")
    page_url = f"{site_url}/alternatives/"

    cards_html = "\n".join(
        f"""        <article class="card compare-card">
          <span class="panel-eyebrow">Replaces {esc(a["saas_name"])} ({esc(a["savings"])})</span>
          <h2><a class="card-link" href="{esc(a["slug"])}.html">{esc(a["short_title"])}</a></h2>
          <p>{esc(a["summary"])}</p>
        </article>"""
        for a in ALTERNATIVES
    )

    json_ld = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "AI Radar Hub", "item": f"{site_url}/"},
                {"@type": "ListItem", "position": 2, "name": "Alternatives", "item": page_url},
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
  <title>Open-Source AI SaaS Alternatives (2027) — AI Radar Hub</title>
  <meta name="description" content="Replace Zapier, ChatGPT Team, Pinecone, Airtable, Cursor, Apify, Heroku, and OpenAI API bills with self-hosted open-source tools tracked live on GitHub.">
  <link rel="canonical" href="{esc(page_url)}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{esc(page_url)}">
  <meta property="og:title" content="Open-Source AI SaaS Alternatives — AI Radar Hub">
  <meta property="og:description" content="Curated self-hosted alternatives to 8 high-cost AI and automation SaaS categories.">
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
          <p class="subtitle">Replace recurring AI &amp; automation SaaS bills with self-hosted tools.</p>
        </div>
      </div>
      <div class="header-meta">
        <a class="nav-link" href="../">Leaderboard</a>
        <a class="nav-link" href="../compare/">Comparisons</a>
        <a class="nav-link" href="../checklist/">Free Checklist</a>
        <span class="badge">Updated: {esc(updated)}</span>
      </div>
    </div>
  </header>

  <main class="container">
    <nav class="breadcrumb" aria-label="Breadcrumbs">
      <ol>
        <li><a href="../">AI Radar Hub</a></li>
        <li><a href="./" aria-current="page">Alternatives</a></li>
      </ol>
    </nav>

    <section class="intro-card">
      <span class="panel-eyebrow">SaaS Replacement Directory · Weekly GitHub Metrics</span>
      <h1 class="page-h1">Open-Source AI &amp; Automation SaaS Alternatives</h1>
      <p class="intro-note">Browse 8 high-cost SaaS categories and pick the right MIT, Apache-2.0, or self-hostable replacement based on live GitHub stars, licenses, and real VPS overhead.</p>
    </section>

    <section class="content-section" aria-label="All SaaS alternative guides">
      <div class="compare-grid">
{cards_html}
      </div>
    </section>

{hosting_section_html(config, "alternatives-index")}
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


def render_checklist_page(updated: str, config: dict) -> str:
    site_url = config.get("siteUrl", "https://tianguozhiwen.github.io/ai-radar-hub/").rstrip("/")
    page_url = f"{site_url}/checklist/"
    gumroad_url = append_utm(
        config.get("gumroadUrl", "https://tianguo6.gumroad.com/l/self-hosted-ai-starter-pack"),
        "utm_source=ai-radar-hub&utm_medium=checklist-page&utm_campaign=starter-pack",
    )

    fixes = [
        (
            "1. Never use localhost inside Docker to reach host Ollama",
            "Inside a container, localhost points to the container itself. Use http://host.docker.internal:11434 (or http://ollama:11434 if both live on the same Compose network). Test from inside the container first with `docker exec -it n8n wget -qO- http://host.docker.internal:11434/api/tags`.",
        ),
        (
            "2. Add extra_hosts on Linux Docker Engine",
            "macOS/Windows Docker Desktop maps host.docker.internal automatically; Linux does not. Add `extra_hosts: [\"host.docker.internal:host-gateway\"]` to your n8n, Dify, or AnythingLLM Compose service.",
        ),
        (
            "3. Bind host Ollama to 0.0.0.0 (not 127.0.0.1)",
            "Set `OLLAMA_HOST=0.0.0.0:11434` (macOS: `launchctl setenv OLLAMA_HOST \"0.0.0.0\"` then restart; Linux systemd: `systemctl edit ollama`). On UFW hosts, allow Docker bridge access: `sudo ufw allow in on docker0 to any port 11434`.",
        ),
        (
            "4. Fix /v1 suffix mismatches & silent 4k context truncation",
            "Native Ollama uses `http://ollama:11434`; OpenAI-compatible SDKs require `http://ollama:11434/v1` + a dummy API key. Because `/v1` clients cannot override `num_ctx` per request, set `OLLAMA_CONTEXT_LENGTH` on the server or pin `PARAMETER num_ctx` in a Modelfile. Confirm with `ollama ps`.",
        ),
        (
            "5. Stop n8n webhooks sticking to localhost:5678",
            "Set `N8N_HOST`, `WEBHOOK_URL=https://n8n.yourdomain.com/` (keep the trailing slash), and `N8N_PROXY_HOPS=1` behind Caddy/Nginx. Remember `/webhook-test/...` only works while listening in the editor—real callers must hit `/webhook/...` with the workflow Active.",
        ),
        (
            "6. Fix Cloudflare 403 Bot Fight Mode on incoming webhooks",
            "In Cloudflare → Security → WAF → Custom rules, match URI Path starts with `/webhook/` and set Action to Skip (Super Bot Fight Mode / Managed Rules) so Stripe, GitHub, and Telegram POST payloads are not blocked.",
        ),
        (
            "7. Never expose 5432, 6333, or 11434 to 0.0.0.0 on a VPS",
            "Docker port mappings bypass common UFW rules. Bind internal services to `127.0.0.1:PORT:PORT` or omit `ports:` entirely so only containers on the shared Docker network can reach Postgres, Qdrant, and Ollama.",
        ),
    ]

    fixes_html = "\n".join(
        f"""        <article class="panel">
          <h3>{esc(title)}</h3>
          <p>{esc(body)}</p>
        </article>"""
        for title, body in fixes
    )

    json_ld = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "AI Radar Hub", "item": f"{site_url}/"},
                {"@type": "ListItem", "position": 2, "name": "Free Troubleshooting Checklist", "item": page_url},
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
  <title>Free Docker, Ollama &amp; n8n Troubleshooting Checklist (2027) — AI Radar Hub</title>
  <meta name="description" content="7 high-frequency Docker networking, Ollama /v1 context truncation, and n8n webhook bug fixes—free sample from the 25-point self-hosting checklist.">
  <link rel="canonical" href="{esc(page_url)}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="{esc(page_url)}">
  <meta property="og:title" content="7 Free Docker, Ollama &amp; n8n Self-Hosting Fixes (2027)">
  <meta property="og:description" content="Fix Connection Refused, silent 4k context truncation, localhost webhooks, Cloudflare 403s, and exposed VPS ports in minutes.">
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
          <p class="subtitle">Free sample: 7 real-world fixes for self-hosted Docker, Ollama &amp; n8n.</p>
        </div>
      </div>
      <div class="header-meta">
        <a class="nav-link" href="../">Leaderboard</a>
        <a class="nav-link" href="../compare/">Comparisons</a>
        <a class="nav-link" href="../alternatives/">Alternatives</a>
        <span class="badge">Updated: {esc(updated)}</span>
      </div>
    </div>
  </header>

  <main class="container">
    <nav class="breadcrumb" aria-label="Breadcrumbs">
      <ol>
        <li><a href="../">AI Radar Hub</a></li>
        <li><a href="./" aria-current="page">Free Checklist</a></li>
      </ol>
    </nav>

    <section class="intro-card">
      <span class="panel-eyebrow">Free Sample · 7 of 25 Production Fixes</span>
      <h1 class="page-h1">Docker, Ollama &amp; n8n Troubleshooting Checklist (2027)</h1>
      <p class="intro-note">Every fix below comes from real errors hit when self-hosting local LLMs, reverse proxies, and webhooks. Bookmark this page—or grab the full $9 Starter Pack with all 25 fixes plus 3 ready-to-run Compose stacks and 3 n8n workflow JSONs.</p>
    </section>

    <section class="content-section" aria-labelledby="fixes-heading">
      <h2 id="fixes-heading">7 Fixes That Save Hours on Day 1</h2>
      <div class="verdict-grid">
{fixes_html}
      </div>
    </section>

    <section class="cta-grid" aria-label="Upgrade to full Starter Pack">
      <article class="panel panel-featured">
        <span class="panel-eyebrow">Want All 25 Fixes + Copy-Paste Configs?</span>
        <h2>{esc(config.get("gumroadTitle", "Self-Hosted AI & Automation Starter Pack ($9)"))}</h2>
        <p>Includes the <strong>remaining 18 fixes</strong> (permissions, <code>N8N_ENCRYPTION_KEY</code> backups, Postgres migration, 60s LLM timeouts, swap/OOM, strict JSON mode), <strong>3 Docker Compose stacks</strong> (Ollama+Open WebUI, n8n+Postgres+Caddy, Qdrant+AnythingLLM), <strong>3 importable n8n workflows</strong>, and the <strong>24-tool CSV matrix</strong>.</p>
        <div class="panel-actions">
          <a class="button-primary" href="{esc(gumroad_url)}" target="_blank" rel="noopener noreferrer" data-track-event="click-gumroad-checklist" data-track-title="Gumroad CTA from Free Checklist">Get the Full $9 Pack →</a>
          <a class="button-secondary" href="https://tianguo6.gumroad.com/l/free-docker-ollama-n8n-checklist?utm_source=ai-radar-hub&amp;utm_medium=checklist-page&amp;utm_campaign=free-sample" target="_blank" rel="noopener noreferrer" data-track-event="click-gumroad-free-sample" data-track-title="Gumroad Free $0+ Sample ZIP">Download Free ZIP ($0+)</a>
        </div>
      </article>

      <article class="panel">
        <span class="panel-eyebrow">Still Picking Your Stack?</span>
        <h2>Compare Self-Hosted Tools First</h2>
        <p>Check live GitHub stars, licenses, RAM footprint, and SaaS savings across 6 head-to-head comparisons and 8 SaaS alternative guides.</p>
        <div class="panel-actions">
          <a class="button-secondary" href="../compare/">View Comparisons →</a>
          <a class="button-secondary" href="../alternatives/">Browse Alternatives →</a>
        </div>
      </article>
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


def write_sitemap(site_url: str, updated: str) -> None:
    base = site_url.rstrip("/")
    urls = [
        (f"{base}/", "1.0"),
        (f"{base}/compare/", "0.9"),
        (f"{base}/alternatives/", "0.9"),
        (f"{base}/checklist/", "0.9"),
    ]
    for c in COMPARISONS:
        urls.append((f"{base}/compare/{c['slug']}.html", "0.8"))
    for a in ALTERNATIVES:
        urls.append((f"{base}/alternatives/{a['slug']}.html", "0.8"))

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

    ALT_DIR.mkdir(parents=True, exist_ok=True)
    (ALT_DIR / "index.html").write_text(render_alternatives_index(updated, config), encoding="utf-8")

    for alt in ALTERNATIVES:
        out_path = ALT_DIR / f"{alt['slug']}.html"
        out_path.write_text(render_alternative_page(alt, tools_by_repo, updated, config), encoding="utf-8")

    CHECKLIST_DIR.mkdir(parents=True, exist_ok=True)
    (CHECKLIST_DIR / "index.html").write_text(render_checklist_page(updated, config), encoding="utf-8")

    write_sitemap(config.get("siteUrl", "https://tianguozhiwen.github.io/ai-radar-hub/"), updated)
    print(
        f"Generated {len(COMPARISONS)} comparison pages + {len(ALTERNATIVES)} alternative pages "
        f"+ checklist/index.html + index pages + sitemap.xml (snapshot {updated})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
