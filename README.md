# AI Radar Hub

Static, zero-backend **Self-Hosted AI & Automation Tools Leaderboard** that auto-updates weekly from live GitHub metrics via GitHub Actions and deploys for **$0/month** on GitHub Pages or Cloudflare Pages.

**Live Site:** https://tianguozhiwen.github.io/ai-radar-hub/

## Head-to-Head Comparisons (`/compare/`)

- [n8n vs Activepieces vs Windmill](https://tianguozhiwen.github.io/ai-radar-hub/compare/n8n-vs-activepieces-vs-windmill.html)
- [Ollama vs llama.cpp vs vLLM](https://tianguozhiwen.github.io/ai-radar-hub/compare/ollama-vs-llamacpp-vs-vllm.html)
- [Dify vs RAGFlow vs AnythingLLM](https://tianguozhiwen.github.io/ai-radar-hub/compare/dify-vs-ragflow-vs-anythingllm.html)
- [Firecrawl vs Crawl4AI vs Playwright](https://tianguozhiwen.github.io/ai-radar-hub/compare/firecrawl-vs-crawl4ai-vs-playwright.html)
- [Supabase vs PocketBase vs NocoDB](https://tianguozhiwen.github.io/ai-radar-hub/compare/supabase-vs-pocketbase-vs-nocodb.html)
- [Cline vs Roo Code](https://tianguozhiwen.github.io/ai-radar-hub/compare/cline-vs-roo-code.html)

## Open-Source SaaS Alternatives (`/alternatives/`)

- [Zapier & Make Alternatives](https://tianguozhiwen.github.io/ai-radar-hub/alternatives/zapier-alternatives.html)
- [ChatGPT Plus & Team Alternatives](https://tianguozhiwen.github.io/ai-radar-hub/alternatives/chatgpt-alternatives.html)
- [Pinecone & Vector DB Alternatives](https://tianguozhiwen.github.io/ai-radar-hub/alternatives/pinecone-alternatives.html)
- [Airtable & Firebase Alternatives](https://tianguozhiwen.github.io/ai-radar-hub/alternatives/airtable-alternatives.html)
- [Cursor & IDE Agent Alternatives](https://tianguozhiwen.github.io/ai-radar-hub/alternatives/cursor-alternatives.html)
- [Apify & Scraping SaaS Alternatives](https://tianguozhiwen.github.io/ai-radar-hub/alternatives/apify-alternatives.html)
- [Heroku, Render & Vercel Alternatives](https://tianguozhiwen.github.io/ai-radar-hub/alternatives/vercel-heroku-alternatives.html)
- [OpenAI API & Gateway Alternatives](https://tianguozhiwen.github.io/ai-radar-hub/alternatives/openai-api-alternatives.html)

## Weekly Growth Digest

Run `python3 scripts/generate_weekly_digest.py` (or let `.github/workflows/weekly-update.yml` run every Monday) to refresh `data/weekly-digest.md` with the top 5 fastest-growing repos and ready-to-post X / Reddit drafts.

## Local Preview

```bash
cd /Users/shang/Documents/worknote/ai-radar-hub
python3 -m http.server 8080
```

Open `http://localhost:8080`.

## Refresh Live GitHub Stats Locally

```bash
python3 scripts/update_radar.py
```

## Push & Auto-Deploy to GitHub Pages (2-Minute Setup)

1. Create a public GitHub repo named `ai-radar-hub`.
2. Push this folder:
   ```bash
   cd /Users/shang/Documents/worknote/ai-radar-hub
   git remote add origin https://github.com/<your-username>/ai-radar-hub.git
   git push -u origin main
   ```
3. In GitHub repo **Settings → Pages → Build and deployment → Source**, select **GitHub Actions**.
4. Done! `.github/workflows/deploy.yml` publishes on every push, and `.github/workflows/weekly-update.yml` automatically pulls fresh GitHub Stars every Monday at 02:00 UTC and redeploys.

## Connect Your Gumroad & Submission Links

Edit [data/site-config.json](data/site-config.json) once your Gumroad product URL and GitHub repo URL are live.

## Free Privacy-Friendly Analytics (Zero Cookies)

Both trackers are optional and disabled by default (zero third-party requests while empty). Configure either or both in [data/site-config.json](data/site-config.json) under `analytics`:

1. **GoatCounter (Recommended — tracks pageviews + outbound CTA clicks):**
   - Sign up for a free site at `https://www.goatcounter.com` (e.g. `tianguo.goatcounter.com`).
   - Put `"goatcounterCode": "tianguo"` into `data/site-config.json`.
   - Automatically tracks `click-gumroad-starter-pack`, `click-submit-sponsor`, `click-tool-<name>-site`, `click-tool-<name>-github`, and `filter-category-<cat>`.
2. **Cloudflare Web Analytics (Free unlimited pageviews & referrers):**
   - Create a site in Cloudflare Dashboard → Analytics & Logs → Web Analytics.
   - Put `"cloudflareToken": "<your-token>"` into `data/site-config.json`.
3. **Built-in UTM tagging:**
   - `gumroadUtm` automatically appends `utm_source=ai-radar-hub&utm_medium=leaderboard&utm_campaign=starter-pack` to the Gumroad CTA link so Gumroad's referrer dashboard attributes clicks even without external analytics.
