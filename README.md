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
