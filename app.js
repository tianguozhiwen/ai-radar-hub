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
  submitLink: document.getElementById("submit-link"),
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

function setCategory(cat) {
  state.category = cat;
  els.category.value = cat;
  els.chips.querySelectorAll("button.chip").forEach((btn) => {
    btn.setAttribute("aria-pressed", String(btn.dataset.category === cat));
  });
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
  allBtn.addEventListener("click", () => setCategory("all"));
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
    chip.addEventListener("click", () => setCategory(cat));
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
              <a href="${escapeHtml(tool.url)}" target="_blank" rel="noopener noreferrer">Site ↗</a>
              ${tool.github_url ? `<a href="${escapeHtml(tool.github_url)}" target="_blank" rel="noopener noreferrer">GitHub</a>` : ""}
            </div>
          </td>
        </tr>
      `;
    })
    .join("");
}

async function loadConfig() {
  try {
    const res = await fetch("data/site-config.json", { cache: "no-store" });
    if (!res.ok) return;
    const cfg = await res.json();
    if (cfg.gumroadTitle) els.gumroadTitle.textContent = cfg.gumroadTitle;
    if (cfg.gumroadDescription) els.gumroadDesc.textContent = cfg.gumroadDescription;
    if (cfg.gumroadUrl) els.gumroadLink.href = cfg.gumroadUrl;
    if (cfg.gumroadCta) els.gumroadLink.textContent = cfg.gumroadCta;
    if (cfg.submitUrl) els.submitLink.href = cfg.submitUrl;
    if (cfg.submitCta) els.submitLink.textContent = cfg.submitCta;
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
  setCategory(e.target.value);
});

els.sort.addEventListener("change", (e) => {
  state.sort = e.target.value;
  render();
});

init();
