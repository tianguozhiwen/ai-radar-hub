# AI Radar Hub

Static, zero-backend **Self-Hosted AI & Automation Tools Leaderboard** that auto-updates weekly from live GitHub metrics via GitHub Actions and deploys for **$0/month** on GitHub Pages or Cloudflare Pages.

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
