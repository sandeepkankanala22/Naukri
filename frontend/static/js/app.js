/**
 * Skill Trend Analyzer — Frontend
 */

const searchForm = document.getElementById("searchForm");
const dashboard = document.getElementById("dashboard");
const emptyState = document.getElementById("emptyState");
const statusArea = document.getElementById("statusArea");
const statusText = document.getElementById("statusText");
const analyzeBtn = document.getElementById("analyzeBtn");
const fallbackPanel = document.getElementById("fallbackPanel");
const fallbackMessage = document.getElementById("fallbackMessage");
const manualBrowserBtn = document.getElementById("manualBrowserBtn");
const importJsonBtn = document.getElementById("importJsonBtn");
const jsonDataEl = document.getElementById("jsonData");

let currentSessionId = null;
const charts = {};

function getKeyword() {
  return document.getElementById("keyword").value.trim();
}

function getPages() {
  return parseInt(document.getElementById("pages").value, 10);
}

function parseErrorDetail(detail) {
  if (!detail) return { message: "Request failed", fallback: null, hint: "" };
  if (typeof detail === "string") return { message: detail, fallback: "paste_json", hint: "" };
  return {
    message: detail.message || "Request failed",
    fallback: detail.fallback || "paste_json",
    hint: detail.hint || "",
  };
}

function showFallback(err) {
  const { message, hint } = parseErrorDetail(err);
  fallbackMessage.textContent = hint ? `${message} — ${hint}` : message;
  fallbackPanel.classList.remove("d-none");
  statusArea.classList.add("d-none");
  emptyState.classList.add("d-none");
}

function hideFallback() {
  fallbackPanel.classList.add("d-none");
}

function renderRankList(elId, items, limit = 10) {
  const el = document.getElementById(elId);
  if (!items || !items.length) {
    el.innerHTML = '<p class="text-muted small mb-0">No data</p>';
    return;
  }
  el.innerHTML = items
    .slice(0, limit)
    .map(
      (item) => `
      <div class="rank-item">
        <span>${item.name}</span>
        <span class="rank-badge">${item.count}</span>
      </div>`
    )
    .join("");
}

function renderBarChart(canvasId, items, color) {
  const top = (items || []).slice(0, 10);
  const labels = top.map((i) => i.name);
  const data = top.map((i) => i.count);

  if (charts[canvasId]) {
    charts[canvasId].destroy();
  }

  const ctx = document.getElementById(canvasId);
  if (!top.length) {
    ctx.parentElement.innerHTML =
      '<p class="text-muted small">No data</p><canvas id="' + canvasId + '" height="280"></canvas>';
    return;
  }

  charts[canvasId] = new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [
        {
          data,
          backgroundColor: color,
          borderRadius: 4,
        },
      ],
    },
    options: {
      indexAxis: "y",
      responsive: true,
      plugins: { legend: { display: false } },
      scales: {
        x: { beginAtZero: true, ticks: { precision: 0 } },
      },
    },
  });
}

function renderInsights(insights) {
  document.getElementById("uniqueSkills").textContent = insights.unique_skills_count || 0;

  const learnList = document.getElementById("learnList");
  learnList.innerHTML = (insights.what_to_learn || [])
    .map((skill) => `<li>${skill}</li>`)
    .join("");

  renderBarChart("skillsChart", insights.top_skills, "#0d6efd");
  renderBarChart("toolsChart", insights.top_tools, "#198754");
  renderBarChart("techChart", insights.top_technologies, "#6f42c1");
  renderBarChart("expChart", insights.experience_distribution, "#fd7e14");

  renderRankList("frameworksList", insights.top_frameworks);
  renderRankList("cloudList", insights.top_cloud);
  renderRankList("companiesList", insights.top_companies);
  renderRankList("citiesList", insights.top_cities);

  const combosEl = document.getElementById("combinationsList");
  const combos = insights.skill_combinations || [];
  combosEl.innerHTML = combos.length
    ? combos
        .map((c) => `<span class="combo-badge">${c.name} <strong>(${c.count})</strong></span>`)
        .join("")
    : '<span class="text-muted small">No combinations found</span>';
}

function showResults(data) {
  currentSessionId = data.session_id;
  document.getElementById("totalJobs").textContent = data.total_jobs;
  document.getElementById("keywordDisplay").textContent = data.keyword;
  dashboard.classList.remove("d-none");
  statusArea.classList.add("d-none");
  hideFallback();

  document.getElementById("exportCsvBtn").disabled = false;
  document.getElementById("exportExcelBtn").disabled = false;

  if (data.insights) {
    renderInsights(data.insights);
  }
}

function downloadExport(type) {
  if (!currentSessionId) return;
  const url = `/api/export/${currentSessionId}/${type}`;
  const link = document.createElement("a");
  link.href = url;
  link.download = "";
  document.body.appendChild(link);
  link.click();
  link.remove();
}

async function runAnalyze(mode = "auto") {
  const keyword = getKeyword();
  const pages = getPages();
  if (!keyword) return;

  analyzeBtn.disabled = true;
  manualBrowserBtn.disabled = true;
  importJsonBtn.disabled = true;
  emptyState.classList.add("d-none");
  dashboard.classList.add("d-none");
  hideFallback();
  statusArea.classList.remove("d-none");

  const modeLabel =
    mode === "manual_browser"
      ? "Opening visible browser for Naukri..."
      : `Scraping Naukri for "${keyword}" (${pages} pages)...`;
  statusText.textContent = modeLabel;

  try {
    const res = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ keyword, pages, mode }),
    });

    const data = await res.json();
    if (!res.ok) {
      showFallback(data.detail);
      statusText.textContent = `Error: ${parseErrorDetail(data.detail).message}`;
      return;
    }

    showResults(data);
  } catch (err) {
    statusText.textContent = `Error: ${err.message}`;
    showFallback({ message: err.message });
  } finally {
    analyzeBtn.disabled = false;
    manualBrowserBtn.disabled = false;
    importJsonBtn.disabled = false;
  }
}

async function runJsonImport() {
  const keyword = getKeyword();
  const jsonData = jsonDataEl.value.trim();
  if (!keyword) {
    alert("Enter a keyword first.");
    return;
  }
  if (!jsonData) {
    alert("Paste Naukri JSON data from DevTools Network tab.");
    return;
  }

  analyzeBtn.disabled = true;
  manualBrowserBtn.disabled = true;
  importJsonBtn.disabled = true;
  emptyState.classList.add("d-none");
  dashboard.classList.add("d-none");
  statusArea.classList.remove("d-none");
  statusText.textContent = "Importing jobs from pasted JSON and analyzing...";

  try {
    const res = await fetch("/api/import-json", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ keyword, json_data: jsonData }),
    });

    const data = await res.json();
    if (!res.ok) {
      const msg = typeof data.detail === "string" ? data.detail : "Import failed";
      statusText.textContent = `Error: ${msg}`;
      fallbackPanel.classList.remove("d-none");
      return;
    }

    showResults(data);
  } catch (err) {
    statusText.textContent = `Error: ${err.message}`;
    fallbackPanel.classList.remove("d-none");
  } finally {
    analyzeBtn.disabled = false;
    manualBrowserBtn.disabled = false;
    importJsonBtn.disabled = false;
  }
}

searchForm.addEventListener("submit", (e) => {
  e.preventDefault();
  runAnalyze("auto");
});

manualBrowserBtn.addEventListener("click", () => runAnalyze("manual_browser"));
importJsonBtn.addEventListener("click", runJsonImport);
document.getElementById("exportCsvBtn").addEventListener("click", () => downloadExport("csv"));
document.getElementById("exportExcelBtn").addEventListener("click", () => downloadExport("excel"));

async function checkHealth() {
  try {
    await fetch("/api/health");
  } catch {
    console.warn("Backend not reachable");
  }
}

checkHealth();
