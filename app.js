const state = {
  tools: [],
  query: "",
  category: "all",
  sort: "score-desc",
};

const els = {
  tbody: document.getElementById("tools-tbody"),
  empty: document.getElementById("empty-state"),
  search: document.getElementById("search-input"),
  category: document.getElementById("category-select"),
  chips: document.getElementById("category-chips"),
  sort: document.getElementById("sort-select"),
  updated: document.getElementById("updated-badge"),
  statTotal: document.getElementById("stat-total"),
  statStars: document.getElementById("stat-stars"),
  statCategories: document.getElementById("stat-categories"),
  statShowing: document.getElementById("stat-showing"),
  gumroadTitle: document.getElementById("gumroad-title"),
  gumroadDesc: document.getElementById("gumroad-desc"),
  gumroadLink: document.getElementById("gumroad-link"),
  gumroadHeroLink: document.getElementById("gumroad-hero-link"),
  headerCtaLink: document.querySelector(".header-meta .cta-link"),
  heroDetailsLink: document.getElementById("hero-details-link"),
  submitLink: document.getElementById("submit-link"),
  hostingHeading: document.getElementById("hosting-heading"),
  hostingSubtitle: document.getElementById("hosting-subtitle"),
  hostingGrid: document.getElementById("hosting-grid"),
  hostingDisclosure: document.getElementById("hosting-disclosure"),
  sponsorEyebrow: document.getElementById("sponsor-eyebrow"),
  sponsorTitle: document.getElementById("sponsor-title"),
  sponsorDesc: document.getElementById("sponsor-desc"),
  sponsorTiers: document.getElementById("sponsor-tiers"),
  sponsorBookLink: document.getElementById("sponsor-book-link"),
};

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function formatStars(n) {
  const num = Number(n) || 0;
  if (num >= 1_000_000) {
    return `${(num / 1_000_000).toFixed(2)}M`;
  }
  if (num >= 1000) {
    return `${(num / 1000).toFixed(num >= 100000 ? 0 : 1)}k`;
  }
  return String(num);
}

function injectStructuredData(tools) {
  const existing = document.getElementById("radar-jsonld");
  if (existing) existing.remove();
  const script = document.createElement("script");
  script.type = "application/ld+json";
  script.id = "radar-jsonld";
  script.textContent = JSON.stringify({
    "@context": "https://schema.org",
    "@type": "ItemList",
    name: "Weekly Self-Hosted AI & Automation Leaderboard",
    numberOfItems: tools.length,
    itemListElement: tools.slice(0, 20).map((tool, index) => ({
      "@type": "ListItem",
      position: index + 1,
      name: tool.name,
      url: tool.url,
    })),
  });
  document.head.appendChild(script);
}

function slugify(value) {
  return String(value ?? "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 60) || "item";
}

function appendUtm(rawUrl, utmQuery) {
  if (!rawUrl || !utmQuery) return rawUrl;
  try {
    const url = new URL(rawUrl);
    const params = new URLSearchParams(utmQuery);
    params.forEach((value, key) => {
      if (!url.searchParams.has(key)) {
        url.searchParams.set(key, value);
      }
    });
    return url.toString();
  } catch {
    return rawUrl;
  }
}

function initAnalytics(analytics) {
  if (!analytics || typeof analytics !== "object") return;

  const gcCode = String(analytics.goatcounterCode ?? "").trim();
  if (gcCode && /^[a-z0-9-]+$/i.test(gcCode) && !document.getElementById("gc-analytics")) {
    const gcScript = document.createElement("script");
    gcScript.id = "gc-analytics";
    gcScript.async = true;
    gcScript.src = "https://gc.zgo.at/count.js";
    gcScript.setAttribute("data-goatcounter", `https://${gcCode}.goatcounter.com/count`);
    document.head.appendChild(gcScript);
  }

  const cfToken = String(analytics.cloudflareToken ?? "").trim();
  if (cfToken && /^[a-z0-9-]+$/i.test(cfToken) && !document.getElementById("cf-analytics")) {
    const cfScript = document.createElement("script");
    cfScript.id = "cf-analytics";
    cfScript.defer = true;
    cfScript.src = "https://static.cloudflareinsights.com/beacon.min.js";
    cfScript.setAttribute("data-cf-beacon", JSON.stringify({ token: cfToken }));
    document.head.appendChild(cfScript);
  }
}

function trackEvent(eventPath, title) {
  const safePath = String(eventPath ?? "").replace(/^\/+/, "");
  if (!safePath) return;
  if (window.goatcounter && typeof window.goatcounter.count === "function") {
    window.goatcounter.count({
      path: safePath,
      title: String(title ?? safePath).slice(0, 200),
      event: true,
    });
  }
}

function setCategory(cat, track = false) {
  state.category = cat;
  els.category.value = cat;
  els.chips.querySelectorAll("button.chip").forEach((btn) => {
    btn.setAttribute("aria-pressed", String(btn.dataset.category === cat));
  });
  if (track) {
    trackEvent(`filter-category-${slugify(cat)}`, `Category Filter: ${cat}`);
  }
  render();
}

function populateCategories(tools) {
  const categories = [...new Set(tools.map((t) => t.category))].sort();
  els.category.innerHTML = '<option value="all">All categories</option>';
  els.chips.innerHTML = "";

  const allBtn = document.createElement("button");
  allBtn.type = "button";
  allBtn.className = "chip";
  allBtn.dataset.category = "all";
  allBtn.setAttribute("aria-pressed", "true");
  allBtn.textContent = `All (${tools.length})`;
  allBtn.addEventListener("click", () => setCategory("all", true));
  els.chips.appendChild(allBtn);

  categories.forEach((cat) => {
    const count = tools.filter((t) => t.category === cat).length;

    const opt = document.createElement("option");
    opt.value = cat;
    opt.textContent = `${cat} (${count})`;
    els.category.appendChild(opt);

    const chip = document.createElement("button");
    chip.type = "button";
    chip.className = "chip";
    chip.dataset.category = cat;
    chip.setAttribute("aria-pressed", "false");
    chip.textContent = `${cat} (${count})`;
    chip.addEventListener("click", () => setCategory(cat, true));
    els.chips.appendChild(chip);
  });

  const totalStars = tools.reduce((sum, t) => sum + (Number(t.stars) || 0), 0);
  els.statTotal.textContent = String(tools.length);
  els.statStars.textContent = formatStars(totalStars);
  els.statCategories.textContent = String(categories.length);
}

function getFilteredTools() {
  const q = state.query.trim().toLowerCase();
  const filtered = state.tools.filter((tool) => {
    const matchesCategory = state.category === "all" || tool.category === state.category;
    if (!matchesCategory) return false;
    if (!q) return true;
    const haystack = [
      tool.name,
      tool.repo,
      tool.category,
      tool.pricing,
      tool.replaces,
      tool.license,
      tool.note,
    ]
      .join(" ")
      .toLowerCase();
    return haystack.includes(q);
  });

  filtered.sort((a, b) => {
    if (state.sort === "name-asc") return a.name.localeCompare(b.name);
    if (state.sort === "stars-desc") return (b.stars || 0) - (a.stars || 0);
    return (b.score || 0) - (a.score || 0) || (b.stars || 0) - (a.stars || 0);
  });

  return filtered;
}

function render() {
  const items = getFilteredTools();
  els.statShowing.textContent = String(items.length);
  els.empty.hidden = items.length > 0;

  els.tbody.innerHTML = items
    .map((tool, idx) => {
      const licenseClass = /MIT|Apache/i.test(tool.license || "") ? "pill pill-good" : "pill";
      const starsLabel = tool.stars ? `★ ${formatStars(tool.stars)}` : "—";
      return `
        <tr>
          <th scope="row">
            <span class="tool-rank">${idx + 1}.</span> ${escapeHtml(tool.name)}
          </th>
          <td>${escapeHtml(tool.category)}</td>
          <td class="stars">${escapeHtml(starsLabel)}</td>
          <td>
            <span class="score">${escapeHtml(tool.score)}</span>
            <span class="trend">${escapeHtml(tool.trend)}</span>
          </td>
          <td class="replaces">${escapeHtml(tool.replaces || "—")}</td>
          <td><span class="${licenseClass}">${escapeHtml(tool.license || tool.pricing)}</span></td>
          <td class="note-cell">${escapeHtml(tool.note)}</td>
          <td>
            <div class="links-cell">
              <a href="${escapeHtml(tool.url)}" target="_blank" rel="noopener noreferrer" data-track-tool="${escapeHtml(tool.name)}" data-track-kind="site">Site ↗</a>
              ${tool.github_url ? `<a href="${escapeHtml(tool.github_url)}" target="_blank" rel="noopener noreferrer" data-track-tool="${escapeHtml(tool.name)}" data-track-kind="github">GitHub</a>` : ""}
            </div>
          </td>
        </tr>
      `;
    })
    .join("");
}

function renderHosting(hosting) {
  if (!hosting || !els.hostingGrid || !Array.isArray(hosting.providers) || hosting.providers.length === 0) {
    return;
  }
  if (hosting.title && els.hostingHeading) els.hostingHeading.textContent = hosting.title;
  if (hosting.subtitle && els.hostingSubtitle) els.hostingSubtitle.textContent = hosting.subtitle;
  if (hosting.disclosure && els.hostingDisclosure) els.hostingDisclosure.textContent = hosting.disclosure;

  els.hostingGrid.innerHTML = hosting.providers
    .map((p) => {
      const slug = slugify(p.slug || p.name);
      return `
        <article class="host-card">
          <header class="host-card-head">
            <span class="pill pill-good">${escapeHtml(p.badge || "Recommended")}</span>
            <h3>${escapeHtml(p.name)}</h3>
            <span class="host-price">${escapeHtml(p.priceHint || "")}</span>
          </header>
          <div class="host-card-body">
            <p><strong>Best for:</strong> ${escapeHtml(p.bestFor || "")}</p>
            <p class="muted-small">${escapeHtml(p.highlights || "")}</p>
          </div>
          <footer>
            <a class="button-secondary" href="${escapeHtml(p.url || "#")}" target="_blank" rel="sponsored noopener noreferrer" data-track-event="click-hosting-${escapeHtml(slug)}-home" data-track-title="Hosting: ${escapeHtml(p.name)} (home)">${escapeHtml(p.cta || "Learn more")} ↗</a>
          </footer>
        </article>
      `;
    })
    .join("");
}

function renderSponsorship(sponsorship) {
  if (!sponsorship || typeof sponsorship !== "object") return;
  if (sponsorship.eyebrow && els.sponsorEyebrow) els.sponsorEyebrow.textContent = sponsorship.eyebrow;
  if (sponsorship.title && els.sponsorTitle) els.sponsorTitle.textContent = sponsorship.title;
  if (sponsorship.description && els.sponsorDesc) els.sponsorDesc.textContent = sponsorship.description;
  if (sponsorship.bookUrl && els.sponsorBookLink) els.sponsorBookLink.href = sponsorship.bookUrl;
  if (sponsorship.bookCta && els.sponsorBookLink) els.sponsorBookLink.textContent = sponsorship.bookCta;
  if (Array.isArray(sponsorship.tiers) && sponsorship.tiers.length > 0 && els.sponsorTiers) {
    els.sponsorTiers.innerHTML = sponsorship.tiers
      .map(
        (tier) => `
          <li>
            <strong>${escapeHtml(tier.name)}</strong> — <span class="tier-price">${escapeHtml(tier.price)}</span>
            <span class="tier-detail">${escapeHtml(tier.detail)}</span>
          </li>
        `
      )
      .join("");
  }
}

async function loadConfig() {
  try {
    const res = await fetch("data/site-config.json", { cache: "no-store" });
    if (!res.ok) return;
    const cfg = await res.json();
    if (cfg.gumroadTitle) els.gumroadTitle.textContent = cfg.gumroadTitle;
    if (cfg.gumroadDescription) els.gumroadDesc.textContent = cfg.gumroadDescription;
    if (cfg.gumroadUrl) {
      els.gumroadLink.href = appendUtm(cfg.gumroadUrl, cfg.gumroadUtm);
      if (els.gumroadHeroLink) {
        const heroUtm = cfg.gumroadUtm
          ? cfg.gumroadUtm.replace("utm_medium=leaderboard", "utm_medium=hero-cta")
          : "utm_source=ai-radar-hub&utm_medium=hero-cta&utm_campaign=starter-pack";
        els.gumroadHeroLink.href = appendUtm(cfg.gumroadUrl, heroUtm);
      }
    }
    if (cfg.gumroadCta) els.gumroadLink.textContent = cfg.gumroadCta;
    if (cfg.submitUrl) els.submitLink.href = cfg.submitUrl;
    if (cfg.submitCta) els.submitLink.textContent = cfg.submitCta;
    renderHosting(cfg.hosting);
    renderSponsorship(cfg.sponsorship);
    initAnalytics(cfg.analytics);
  } catch {
    // Keep default HTML fallback copy
  }
}

async function init() {
  await loadConfig();
  try {
    const res = await fetch("data/tools.json", { cache: "no-store" });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const payload = await res.json();
    state.tools = Array.isArray(payload.tools) ? payload.tools : [];
    if (payload.updated) {
      els.updated.textContent = `Updated: ${payload.updated}`;
    }
    populateCategories(state.tools);
    injectStructuredData(state.tools);
    render();
  } catch (err) {
    els.empty.hidden = false;
    els.empty.textContent =
      "Could not load data/tools.json. Serve this folder over HTTP (e.g. python3 -m http.server 8080).";
    console.error(err);
  }
}

els.search.addEventListener("input", (e) => {
  state.query = e.target.value;
  render();
});

els.category.addEventListener("change", (e) => {
  setCategory(e.target.value, true);
});

els.sort.addEventListener("change", (e) => {
  state.sort = e.target.value;
  render();
});

els.gumroadLink.addEventListener("click", () => {
  trackEvent("click-gumroad-starter-pack", "Gumroad Starter Pack CTA (Footer)");
});

if (els.gumroadHeroLink) {
  els.gumroadHeroLink.addEventListener("click", () => {
    trackEvent("click-gumroad-hero-cta", "Gumroad Starter Pack CTA (Hero)");
  });
}

if (els.headerCtaLink) {
  els.headerCtaLink.addEventListener("click", () => {
    trackEvent("click-header-starter-pack", "Header Starter Pack Jump");
  });
}

if (els.heroDetailsLink) {
  els.heroDetailsLink.addEventListener("click", () => {
    trackEvent("click-hero-whats-inside", "Hero What's Inside Jump");
  });
}

els.submitLink.addEventListener("click", () => {
  trackEvent("click-submit-tool", "Submit a Free Tool CTA");
});

if (els.sponsorBookLink) {
  els.sponsorBookLink.addEventListener("click", () => {
    trackEvent("click-sponsor-book", "Book a Sponsor Slot CTA");
  });
}

document.addEventListener("click", (e) => {
  const link = e.target.closest("a[data-track-event]");
  if (!link) return;
  trackEvent(link.dataset.trackEvent, link.dataset.trackTitle || link.dataset.trackEvent);
});

els.tbody.addEventListener("click", (e) => {
  const link = e.target.closest("a[data-track-tool]");
  if (!link) return;
  const toolName = link.dataset.trackTool;
  const kind = link.dataset.trackKind || "site";
  trackEvent(`click-tool-${slugify(toolName)}-${slugify(kind)}`, `${toolName} (${kind})`);
});

init();
