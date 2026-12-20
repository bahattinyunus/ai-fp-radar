(function () {
  "use strict";

  const VALID_TABS = new Set([
    "privacy",
    "coding",
    "students",
    "aggregators",
    "apis",
    "startups",
    "local",
    "openrouter",
  ]);
  const VALID_SORTS = new Set(["fp", "quality", "cost"]);

  const state = {
    data: null,
    activeTab: "privacy",
    catalogQuery: "",
    benchQuery: "",
    benchProvider: "",
    benchMinAa: 0,
    benchSort: "fp",
    benchView: "pareto",
    fxRate: 51.42,
    useVat: true,
    simRequests: 1000,
    simInTokens: 4000,
    simOutTokens: 1000,
    simCacheHit: 0.7,
    privacyRiskFilter: "all",
    studentsTrOnly: false,
    vramFilter: 16,
    orFreeOnly: false,
    orMinCtx: 0,
    orMaxOut: null,
    orLimit: 50,
    budget: "0",
    profile: "indie",
    privacyStrict: false,
  };

  let lastBenchRows = [];
  let lastArbRows = [];

  function esc(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function fmtTry(val) {
    if (val === null || val === undefined || Number.isNaN(val)) return "—";
    return "₺" + Number(val).toLocaleString("tr-TR", { maximumFractionDigits: 2 });
  }

  function fmtUsd(val, maxDec = 4) {
    if (val === null || val === undefined || Number.isNaN(val)) return "—";
    return "$" + Number(val).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: maxDec });
  }

  function slugId(name) {
    return String(name || "")
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-|-$/g, "");
  }

  function daysUntil(isoDate) {
    if (!isoDate) return null;
    const target = new Date(isoDate + "T00:00:00Z");
    if (Number.isNaN(target.getTime())) return null;
    const now = new Date();
    const todayUtc = Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate());
    return Math.round((target.getTime() - todayUtc) / 86400000);
  }

  function downloadCsv(filename, headers, rows) {
    const csvEsc = (v) => {
      const s = String(v ?? "");
      return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
    };
    const lines = [headers.map(csvEsc).join(",")];
    for (const r of rows) lines.push(r.map(csvEsc).join(","));
    const blob = new Blob(["\uFEFF" + lines.join("\n")], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  }

  function syncUrlState() {
    try {
      const params = new URLSearchParams(window.location.search);
      params.set("fx", String(state.fxRate));
      params.set("tab", state.activeTab);
      params.set("sort", state.benchSort);
      window.history.replaceState(null, "", "?" + params.toString() + window.location.hash);
    } catch (_e) {
      // Ignore in restricted environments
    }
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    const btn = document.getElementById("theme-toggle");
    if (btn) btn.textContent = theme === "light" ? "🌙" : "☀️";
    try {
      localStorage.setItem("ai-fp-radar-theme", theme);
    } catch (_e) {
      // Ignore
    }
  }

  function initTheme() {
    let saved = "dark";
    try {
      saved = localStorage.getItem("ai-fp-radar-theme") || "dark";
    } catch (_e) {
      saved = "dark";
    }
    applyTheme(saved === "light" ? "light" : "dark");
  }

  async function loadData() {
    if (window.RADAR_DATA) return window.RADAR_DATA;
    const resp = await fetch("data/radar-bundle.json");
    if (!resp.ok) throw new Error("Veri paketi yüklenemedi.");
    return resp.json();
  }

  function renderAlerts() {
    const container = document.getElementById("urgent-alerts");
    const deals = state.data.datasets.student_deals;
    const cards = [];

    for (const d of deals.active_deals || []) {
      if (d.deadline) {
        const left = daysUntil(d.deadline);
        const cd =
          left === null ? "" : left >= 0 ? ` (${left} gün kaldı)` : ` (Süresi doldu: ${Math.abs(left)} gün önce)`;
        cards.push(`
          <div class="alert-card">
            <span class="alert-title">⏰ SON TARİH: ${esc(d.deadline)}${esc(cd)} — ${esc(d.program)}</span>
            <span class="alert-desc">${esc(d.offer)} (Normal: ${esc(d.normal_value)})</span>
          </div>
        `);
      }
    }
    for (const ev of deals.critical_price_events || []) {
      const left = daysUntil(ev.date);
      const cd = left === null ? "" : left >= 0 ? ` (${left} gün kaldı)` : ` (Geçti: ${Math.abs(left)} gün önce)`;
      cards.push(`
        <div class="alert-card danger">
          <span class="alert-title">⚡ KRİTİK FİYAT DEĞİŞİKLİĞİ: ${esc(ev.date)}${esc(cd)}</span>
          <span class="alert-desc">${esc(ev.event)}</span>
        </div>
      `);
    }
    container.innerHTML = cards.join("");
  }

  function renderKpis() {
    const ds = state.data.datasets;
    const snap = state.data.snapshot_summary;
    const models = ds.benchmarks.models || [];
    const topFp = [...models].sort((a, b) => (b.fp_score || 0) - (a.fp_score || 0))[0];
    const paretoCount = models.filter((m) => m.is_pareto_optimal).length;
    const trStudentCount = (ds.student_deals.active_deals || []).filter((d) => d.turkey_eligible === true).length;

    const kpis = [
      {
        label: "İzlenen Abonelik Planı",
        val: (ds.subscriptions.subscriptions || []).length,
        sub: `Referans Kur: ${ds.subscriptions.reference_fx.rate} TL`,
      },
      {
        label: "En Yüksek F/P Skoru",
        val: topFp ? `${topFp.fp_score}` : "—",
        sub: topFp ? `${topFp.model} (${paretoCount} Pareto model)` : "",
      },
      {
        label: "TR Aktif Öğrenci Fırsatı",
        val: trStudentCount,
        sub: `+${(ds.student_deals.expired_or_trap_deals || []).length} kapanmış/tuzak kayıtlı`,
      },
      {
        label: "Canlı OpenRouter Modeli",
        val: snap ? snap.total_models : (ds.free_apis.free_apis || []).length,
        sub: snap
          ? `${snap.free_models_count} ücretsiz · ${snap.dynamic_models_count || 0} dinamik router`
          : "Kartsız erişim seçenekleri",
      },
    ];

    document.getElementById("kpi-grid").innerHTML = kpis
      .map(
        (k) => `
      <div class="kpi-card">
        <div class="kpi-label">${esc(k.label)}</div>
        <div class="kpi-val">${esc(k.val)}</div>
        <div class="kpi-sub">${esc(k.sub)}</div>
      </div>
    `
      )
      .join("");
  }

  function renderTabCounts() {
    const ds = state.data.datasets;
    const map = {
      privacy: (ds.privacy_matrix.services || []).length,
      coding:
        (ds.coding_tools.global_coding_tools || []).length +
        (ds.coding_tools.china_coding_plans || []).length,
      students:
        (ds.student_deals.active_deals || []).length +
        (ds.student_deals.expired_or_trap_deals || []).length,
      aggregators: (ds.aggregators.aggregators || []).length,
      apis:
        (ds.free_apis.free_apis || []).length +
        (ds.gateways_and_hosts.gateways || []).length +
        (ds.gateways_and_hosts.open_weight_hosts || []).length,
      startups: (ds.startup_credits.programs || []).length,
      local: (ds.local_llms.hardware_tiers || []).reduce((acc, t) => acc + (t.models || []).length, 0),
      openrouter: (state.data.openrouter_models || []).length,
    };
    for (const [key, val] of Object.entries(map)) {
      const el = document.getElementById("count-" + key);
      if (el) el.textContent = String(val);
    }
  }

  function populateProviderDropdown() {
    const sel = document.getElementById("bench-provider");
    const providers = [...new Set((state.data.datasets.benchmarks.models || []).map((m) => m.provider))].sort();
    sel.innerHTML =
      '<option value="">Tüm Sağlayıcılar</option>' +
      providers.map((p) => `<option value="${esc(p)}">${esc(p)}</option>`).join("");
  }

  function renderParetoSvg(rows) {
    const chartEl = document.getElementById("bench-chart");
    if (!rows.length) {
      chartEl.innerHTML = `<p class="muted">Filtreye uyan model bulunamadı.</p>`;
      return;
    }

    const W = 820;
    const H = 310;
    const padL = 56;
    const padR = 26;
    const padT = 22;
    const padB = 46;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;

    const costs = rows.map((r) => Math.max(r.cost_per_task_usd, 0.01));
    const minLog = Math.log10(Math.min(...costs) * 0.72);
    const maxLog = Math.log10(Math.max(...costs) * 1.28);
    const logSpan = Math.max(maxLog - minLog, 0.5);

    const aas = rows.map((r) => r.aa_index);
    const minAa = Math.max(0, Math.floor(Math.min(...aas) - 4));
    const maxAa = Math.ceil(Math.max(...aas) + 3);
    const aaSpan = Math.max(maxAa - minAa, 5);

    const xOf = (c) => padL + ((Math.log10(Math.max(c, 0.01)) - minLog) / logSpan) * plotW;
    const yOf = (a) => padT + plotH - ((a - minAa) / aaSpan) * plotH;

    const tickCosts = [0.05, 0.1, 0.25, 0.5, 1, 2, 5, 10, 20, 40].filter(
      (t) => Math.log10(t) >= minLog && Math.log10(t) <= maxLog
    );
    const tickAas = [];
    for (let v = Math.ceil(minAa / 5) * 5; v <= maxAa; v += 5) tickAas.push(v);

    const paretoPts = rows
      .filter((r) => r.is_pareto_optimal)
      .sort((a, b) => a.cost_per_task_usd - b.cost_per_task_usd);

    const polyPoints = paretoPts.map((p) => `${xOf(p.cost_per_task_usd).toFixed(1)},${yOf(p.aa_index).toFixed(1)}`).join(" ");

    const gridLines = [
      ...tickAas.map(
        (t) => `
          <line x1="${padL}" y1="${yOf(t).toFixed(1)}" x2="${W - padR}" y2="${yOf(t).toFixed(1)}" stroke="currentColor" stroke-opacity="0.1" />
          <text x="${padL - 8}" y="${(yOf(t) + 4).toFixed(1)}" text-anchor="end" fill="currentColor" opacity="0.65" font-size="11">${t}</text>
        `
      ),
      ...tickCosts.map(
        (t) => `
          <line x1="${xOf(t).toFixed(1)}" y1="${padT}" x2="${xOf(t).toFixed(1)}" y2="${padT + plotH}" stroke="currentColor" stroke-opacity="0.08" stroke-dasharray="3 4" />
          <text x="${xOf(t).toFixed(1)}" y="${padT + plotH + 18}" text-anchor="middle" fill="currentColor" opacity="0.65" font-size="11">$${t}</text>
        `
      ),
    ].join("");

    const pointsSvg = rows
      .map((r) => {
        const x = xOf(r.cost_per_task_usd);
        const y = yOf(r.aa_index);
        const isP = Boolean(r.is_pareto_optimal);
        const fill = isP ? "#10b981" : "#06b6d4";
        const shortName = r.model.replace(" Max", "").replace(" High", "").replace(" Xhigh", "");
        const labelOffset = y < padT + 20 ? 15 : -10;
        return `
          <g class="pareto-point" data-model="${esc(r.model)}" data-row-id="bench-row-${slugId(r.model)}">
            ${isP ? `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="10" fill="#10b981" fill-opacity="0.18" />` : ""}
            <circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${isP ? 6 : 4.5}" fill="${fill}" stroke="#070b14" stroke-width="1.2" />
            <text x="${x.toFixed(1)}" y="${(y + labelOffset).toFixed(1)}" text-anchor="middle" fill="currentColor" opacity="${isP ? 0.95 : 0.72}" font-size="10.2" font-weight="${isP ? 700 : 500}">${esc(shortName)}</text>
          </g>
        `;
      })
      .join("");

    chartEl.innerHTML = `
      <svg class="pareto-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="Pareto sınırı grafiği: sol üst daha iyi">
        ${gridLines}
        <line x1="${padL}" y1="${padT + plotH}" x2="${W - padR}" y2="${padT + plotH}" stroke="currentColor" stroke-opacity="0.28" />
        <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${padT + plotH}" stroke="currentColor" stroke-opacity="0.28" />
        ${paretoPts.length >= 2 ? `<polyline points="${polyPoints}" fill="none" stroke="#10b981" stroke-width="2" stroke-dasharray="5 4" />` : ""}
        ${pointsSvg}
        <text x="${padL + plotW / 2}" y="${H - 6}" text-anchor="middle" fill="currentColor" opacity="0.7" font-size="11.5">Görev Başına Ortalama Maliyet (USD, log ölçek) — Sola doğru daha ucuz</text>
        <text transform="translate(16 ${padT + plotH / 2}) rotate(-90)" text-anchor="middle" fill="currentColor" opacity="0.7" font-size="11.5">AA Kalite Endeksi — Yukarı doğru daha iyi</text>
      </svg>
    `;

    const tooltip = document.getElementById("pareto-tooltip");
    const byModel = new Map(rows.map((r) => [r.model, r]));

    chartEl.querySelectorAll(".pareto-point").forEach((g) => {
      g.addEventListener("mouseenter", (ev) => {
        const m = byModel.get(g.dataset.model);
        if (!m) return;
        tooltip.innerHTML = `
          <strong>${esc(m.model)}</strong> ${m.is_pareto_optimal ? "★" : ""}<br/>
          Sağlayıcı: ${esc(m.provider)}<br/>
          AA Kalite: <strong>${esc(m.aa_index)}</strong><br/>
          Görev Başı: <strong>${fmtUsd(m.cost_per_task_usd)}</strong><br/>
          F/P Skoru: <strong>${esc(m.fp_score)}</strong>
        `;
        tooltip.hidden = false;
        positionTooltip(ev, tooltip);
      });
      g.addEventListener("mousemove", (ev) => positionTooltip(ev, tooltip));
      g.addEventListener("mouseleave", () => {
        tooltip.hidden = true;
      });
      g.addEventListener("click", () => {
        const row = document.getElementById(g.dataset.rowId);
        if (!row) return;
        row.scrollIntoView({ behavior: "smooth", block: "center" });
        row.classList.add("row-highlight");
        setTimeout(() => row.classList.remove("row-highlight"), 2200);
      });
    });
  }

  function positionTooltip(ev, el) {
    const x = Math.min(window.innerWidth - 280, ev.clientX + 14);
    const y = Math.min(window.innerHeight - 130, ev.clientY + 14);
    el.style.left = Math.max(10, x) + "px";
    el.style.top = Math.max(10, y) + "px";
  }

  function renderBenchmarks() {
    const bench = state.data.datasets.benchmarks;
    const q = state.benchQuery.trim().toLowerCase();
    let rows = (bench.models || []).filter(
      (m) =>
        (!q || m.model.toLowerCase().includes(q) || m.provider.toLowerCase().includes(q)) &&
        (!state.benchProvider || m.provider === state.benchProvider) &&
        m.aa_index >= state.benchMinAa
    );

    if (state.benchSort === "quality") {
      rows.sort((a, b) => b.aa_index - a.aa_index);
    } else if (state.benchSort === "cost") {
      rows.sort((a, b) => a.cost_per_task_usd - b.cost_per_task_usd);
    } else {
      rows.sort((a, b) => (b.fp_score || 0) - (a.fp_score || 0));
    }

    lastBenchRows = rows;

    if (state.benchView === "pareto") {
      renderParetoSvg(rows);
    } else {
      const topChart = rows.slice(0, 8);
      const maxVal =
        state.benchSort === "quality"
          ? Math.max(...topChart.map((r) => r.aa_index), 1)
          : state.benchSort === "cost"
          ? Math.max(...topChart.map((r) => r.cost_per_task_usd), 1)
          : Math.max(...topChart.map((r) => r.fp_score || 0), 1);

      document.getElementById("bench-chart").innerHTML = topChart
        .map((r) => {
          const val =
            state.benchSort === "quality"
              ? r.aa_index
              : state.benchSort === "cost"
              ? r.cost_per_task_usd
              : r.fp_score || 0;
          const pct = Math.max(4, Math.round((val / maxVal) * 100));
          const label =
            state.benchSort === "quality"
              ? `AA ${r.aa_index}`
              : state.benchSort === "cost"
              ? `$${r.cost_per_task_usd}/task`
              : `F/P ${r.fp_score}`;
          return `
            <div class="bar-row">
              <span class="bar-label" title="${esc(r.model)}">${r.is_pareto_optimal ? "★ " : ""}${esc(r.model)}</span>
              <div class="bar-track"><div class="bar-fill" style="width:${pct}%"></div></div>
              <span class="bar-meta">${esc(label)}</span>
            </div>
          `;
        })
        .join("");
    }

    document.getElementById("bench-tbody").innerHTML = rows
      .map((r) => {
        const io =
          r.input_per_1m_usd !== null
            ? `$${r.input_per_1m_usd.toFixed(2)} / $${r.output_per_1m_usd.toFixed(2)}`
            : "Açık / 3. parti";
        const paretoBadge = r.is_pareto_optimal
          ? `<span class="badge badge-pareto" title="Pareto-optimal">★ Pareto</span>`
          : "";
        return `
          <tr id="bench-row-${slugId(r.model)}">
            <td><strong>${esc(r.model)}</strong>${paretoBadge}</td>
            <td>${esc(r.provider)}</td>
            <td class="num"><span class="badge badge-cyan">${esc(r.aa_index)}</span></td>
            <td class="num">${esc(io)}</td>
            <td class="num"><strong>${fmtUsd(r.cost_per_task_usd)}</strong></td>
            <td class="num"><span class="badge badge-emerald">${esc(r.fp_score)}</span></td>
            <td>${esc(r.pricing_note)} <a class="src-link" href="${esc(r.source_url)}" target="_blank" rel="noopener">↗</a></td>
          </tr>
        `;
      })
      .join("");

    document.getElementById("bench-cache-note").textContent = bench.cache_note || "";
  }

  function renderSimulator() {
    const models = (state.data.datasets.benchmarks.models || []).filter(
      (m) => m.input_per_1m_usd !== null && m.output_per_1m_usd !== null
    );
    const totalInM = (state.simRequests * state.simInTokens) / 1_000_000;
    const totalOutM = (state.simRequests * state.simOutTokens) / 1_000_000;
    const cacheHit = state.simCacheHit;

    const rows = models
      .map((m) => {
        const inP = m.input_per_1m_usd;
        const outP = m.output_per_1m_usd;
        const uncached = totalInM * inP + totalOutM * outP;
        const cacheP =
          m.cache_input_per_1m_usd !== null && m.cache_input_per_1m_usd !== undefined
            ? m.cache_input_per_1m_usd
            : inP * 0.1;
        const cached = totalInM * ((1 - cacheHit) * inP + cacheHit * cacheP) + totalOutM * outP;
        const cachedTry = cached * state.fxRate;
        const savings = uncached > 0 ? ((uncached - cached) / uncached) * 100 : 0;
        return {
          model: m.model,
          provider: m.provider,
          aa_index: m.aa_index,
          uncached,
          cached,
          cachedTry,
          savings,
          officialCache: m.cache_input_per_1m_usd !== null && m.cache_input_per_1m_usd !== undefined,
        };
      })
      .sort((a, b) => a.cached - b.cached);

    const cheapest = rows[0];
    const best50 = rows.find((r) => r.aa_index >= 50);
    const avgSave = rows.length ? rows.reduce((acc, r) => acc + r.savings, 0) / rows.length : 0;

    document.getElementById("sim-summary").innerHTML = `
      <div class="kpi-card">
        <div class="kpi-label">En Ucuz API</div>
        <div class="kpi-val">${cheapest ? fmtUsd(cheapest.cached, 2) : "—"}</div>
        <div class="kpi-sub">${cheapest ? `${esc(cheapest.model)} (${fmtTry(cheapest.cachedTry)})` : ""}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">AA ≥ 50 En Verimli</div>
        <div class="kpi-val">${best50 ? fmtUsd(best50.cached, 2) : "—"}</div>
        <div class="kpi-sub">${best50 ? `${esc(best50.model)} (${fmtTry(best50.cachedTry)})` : ""}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Ort. Cache Tasarrufu</div>
        <div class="kpi-val">%${avgSave.toFixed(1)}</div>
        <div class="kpi-sub">${(totalInM + totalOutM).toFixed(2)}M token / ay hacim</div>
      </div>
    `;

    document.getElementById("sim-tbody").innerHTML = rows
      .map((r) => {
        const subBadge =
          r.cachedTry <= 1000
            ? `<span class="badge badge-emerald">Abonelikten ucuz</span>`
            : `<span class="badge badge-amber">Abonelik daha mantıklı</span>`;
        return `
          <tr>
            <td><strong>${esc(r.model)}</strong>${r.officialCache ? ' <span class="badge badge-cyan">Resmî cache</span>' : ""}</td>
            <td class="num">${esc(r.aa_index)}</td>
            <td class="num">${fmtUsd(r.uncached, 2)}</td>
            <td class="num"><strong>${fmtUsd(r.cached, 2)}</strong></td>
            <td class="num">${fmtTry(r.cachedTry)}</td>
            <td class="num">%${r.savings.toFixed(1)}</td>
            <td>${subBadge}</td>
          </tr>
        `;
      })
      .join("");
  }

  function renderArbitrage() {
    const dsSubs = state.data.datasets.subscriptions;
    const subs = dsSubs.subscriptions || [];
    const baseVat = dsSubs.reference_fx.tr_vat_rate || 0.2;
    const vatMult = state.useVat ? 1 + baseVat : 1.0;

    let localWins = 0;
    let webWins = 0;
    let bestSave = null;
    const rows = [];

    for (const s of subs) {
      let webUsd = null;
      if (s.plan === "ChatGPT Go" && s.tr_web_with_vat_usd !== null && s.tr_web_with_vat_usd !== undefined) {
        webUsd = state.useVat ? s.tr_web_with_vat_usd : s.tr_web_with_vat_usd / (1 + baseVat);
      } else if (s.us_web_usd !== null && s.us_web_usd !== undefined) {
        webUsd = s.us_web_usd * vatMult;
      }
      const webTry = webUsd !== null ? Math.round(webUsd * state.fxRate) : null;
      const localTry = s.tr_store_or_local_try;
      const localName = s.local_channel_name || "TR Mağaza";

      const breakEvenFx =
        s.us_web_usd && s.us_web_usd > 0 && localTry && localTry > 0
          ? localTry / (s.us_web_usd * vatMult)
          : null;

      let advText = s.cheaper_channel;
      let badge = `<span class="badge badge-cyan">${esc(s.cheaper_channel)}</span>`;

      if (webTry !== null && localTry !== null) {
        const diff = webTry - localTry;
        const annual = s.billing_period === "yearly" ? diff : diff * 12;
        if (diff > 15) {
          localWins++;
          advText = `${localName} ~${fmtTry(diff)} ucuz (yıllık ~${fmtTry(annual)})`;
          badge = `<span class="badge badge-emerald">${esc(localName)} ~${fmtTry(diff)} ucuz</span><br/><span class="muted small-note">yıllık ~${fmtTry(annual)}</span>`;
          if (!bestSave || diff > bestSave.diff) bestSave = { plan: s.plan, channel: localName, diff };
        } else if (diff < -15) {
          webWins++;
          const absDiff = Math.abs(diff);
          const absAnn = Math.abs(annual);
          advText = `Web ~${fmtTry(absDiff)} ucuz (yıllık ~${fmtTry(absAnn)})`;
          badge = `<span class="badge badge-amber">Web ~${fmtTry(absDiff)} ucuz</span><br/><span class="muted small-note">yıllık ~${fmtTry(absAnn)}</span>`;
          if (!bestSave || absDiff > bestSave.diff) bestSave = { plan: s.plan, channel: "Web", diff: absDiff };
        } else {
          advText = "Neredeyse eşit";
          badge = `<span class="badge badge-cyan">Neredeyse eşit</span>`;
        }
      }

      rows.push({ s, webTry, localTry, breakEvenFx, advText, badge });
    }

    lastArbRows = rows;

    const bestText = bestSave
      ? `En büyük fark: <strong>${esc(bestSave.plan)}</strong> (${esc(bestSave.channel)} ~${fmtTry(bestSave.diff)} avantajlı)`
      : "";
    document.getElementById("arb-summary").innerHTML = `
      1 USD = <strong>${state.fxRate.toFixed(2)} TL</strong> (${state.useVat ? "+%20 KDV dahil" : "KDV hariç"}):
      <strong style="color:var(--emerald)">${localWins}</strong> planda yerel mağaza,
      <strong style="color:var(--amber)">${webWins}</strong> planda Web daha avantajlı. ${bestText}
    `;

    document.getElementById("arb-tbody").innerHTML = rows
      .map(
        ({ s, webTry, localTry, breakEvenFx, badge }) => `
          <tr>
            <td><strong>${esc(s.plan)}</strong><br/><span class="muted">${esc(s.provider)}</span></td>
            <td class="num">${s.us_web_usd !== null ? "$" + s.us_web_usd : "Yerel TL"}</td>
            <td class="num">${webTry !== null ? fmtTry(webTry) : "—"}</td>
            <td class="num"><strong>${localTry !== null ? fmtTry(localTry) : "—"}</strong>${s.local_channel_name ? `<br/><span class="muted small-note">${esc(s.local_channel_name)}</span>` : ""}</td>
            <td class="num">${breakEvenFx !== null ? "₺" + breakEvenFx.toFixed(2) : "—"}</td>
            <td>${badge}</td>
            <td>${esc(s.notes)} <a class="src-link" href="${esc(s.source_url)}" target="_blank" rel="noopener">↗</a></td>
          </tr>
        `
      )
      .join("");
  }

  function matchesQuery(obj, q) {
    if (!q) return true;
    return JSON.stringify(obj).toLowerCase().includes(q);
  }

  function wireCopyButtons(container) {
    container.querySelectorAll(".btn-copy").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const text = btn.dataset.copy || "";
        try {
          if (navigator.clipboard && navigator.clipboard.writeText) {
            await navigator.clipboard.writeText(text);
          } else {
            const ta = document.createElement("textarea");
            ta.value = text;
            document.body.appendChild(ta);
            ta.select();
            document.execCommand("copy");
            ta.remove();
          }
          btn.textContent = "Kopyalandı ✓";
          setTimeout(() => {
            btn.textContent = "Kopyala";
          }, 1600);
        } catch (_e) {
          btn.textContent = "Hata";
        }
      });
    });
  }

  function renderTabContent() {
    const el = document.getElementById("tab-content");
    const ds = state.data.datasets;
    const q = state.catalogQuery.trim().toLowerCase();

    if (state.activeTab === "privacy") {
      const pm = ds.privacy_matrix;
      const riskFilter = state.privacyRiskFilter;
      const items = (pm.services || []).filter((s) => {
        if (!matchesQuery(s, q)) return false;
        const lv = s.risk_level || "medium";
        if (riskFilter === "high") return lv === "critical" || lv === "high";
        if (riskFilter === "medium") return lv === "medium";
        if (riskFilter === "low") return lv === "low" || lv === "local";
        return true;
      });
      el.innerHTML = `
        <div class="alert-card danger" style="margin-bottom:0.95rem;">
          <span class="alert-title">🛡️ Altın Gizlilik Kuralı</span>
          <span class="alert-desc">${esc(pm.golden_rule)}</span>
        </div>
        <div class="filter-bar" id="privacy-filters">
          <button type="button" class="pill ${riskFilter === "all" ? "active" : ""}" data-risk="all">Tümü</button>
          <button type="button" class="pill ${riskFilter === "high" ? "active" : ""}" data-risk="high">Kritik / Yüksek</button>
          <button type="button" class="pill ${riskFilter === "medium" ? "active" : ""}" data-risk="medium">Orta</button>
          <button type="button" class="pill ${riskFilter === "low" ? "active" : ""}" data-risk="low">Düşük / Yerel</button>
        </div>
        <div class="cards-grid">
          ${items
            .map((s) => {
              const lv = s.risk_level || "medium";
              const badgeCls =
                lv === "local" || lv === "low"
                  ? "badge-emerald"
                  : lv === "critical" || lv === "high"
                  ? "badge-rose"
                  : "badge-amber";
              return `
                <article class="card">
                  <div class="card-head">
                    <h3>${esc(s.service)}</h3>
                    <span class="badge ${badgeCls}">${esc(s.jurisdiction)}</span>
                  </div>
                  <p><strong>Eğitim / Risk:</strong> ${esc(s.default_training_or_risk)}</p>
                  <p><strong>Disk KV Cache:</strong> ${esc(s.disk_kv_cache || "—")}</p>
                  <p><strong>ZDR İstisnaları:</strong> ${esc(s.zdr_exceptions)}</p>
                  <p><strong>Önlem:</strong> ${esc(s.mitigation)}</p>
                  ${s.source_url ? `<a href="${esc(s.source_url)}" target="_blank" rel="noopener">Resmî kaynak ↗</a>` : ""}
                </article>
              `;
            })
            .join("")}
        </div>
      `;
      el.querySelectorAll("#privacy-filters .pill").forEach((b) => {
        b.addEventListener("click", () => {
          state.privacyRiskFilter = b.dataset.risk;
          renderTabContent();
        });
      });
      return;
    }

    if (state.activeTab === "coding") {
      const ct = ds.coding_tools;
      const globals = (ct.global_coding_tools || []).filter((x) => matchesQuery(x, q));
      const chinas = (ct.china_coding_plans || []).filter((x) => matchesQuery(x, q));
      el.innerHTML = `
        <h3 class="section-subhead">Küresel Kodlama Ajanları &amp; IDE'ler</h3>
        <div class="cards-grid">
          ${globals
            .map(
              (t) => `
            <article class="card">
              <div class="card-head"><h3>${esc(t.name)}</h3><span class="badge badge-cyan">Global</span></div>
              <p><strong>Ücretsiz:</strong> ${esc(t.free_tier)}</p>
              <p><strong>Ücretli:</strong> ${esc(t.paid_plans)}</p>
              <p><strong>Kota &amp; Tuzaklar:</strong> ${esc(t.quota_and_traps)}</p>
              <a href="${esc(t.source_url)}" target="_blank" rel="noopener">Resmî kaynak ↗</a>
            </article>
          `
            )
            .join("")}
        </div>
        <h3 class="section-subhead">Çin Merkezli Coding Plan'leri (Yargı Bölgesi Uyarılı)</h3>
        <div class="cards-grid">
          ${chinas
            .map(
              (c) => `
            <article class="card">
              <div class="card-head"><h3>${esc(c.name)}</h3><span class="badge badge-amber">Çin Yargı Bölgesi</span></div>
              <p><strong>Fiyat:</strong> ${esc(c.pricing)}</p>
              <p><strong>Modeller:</strong> ${esc((c.models || []).join(", "))}</p>
              <p><strong>Limitler:</strong> ${esc(c.limits)}</p>
              <p><strong>Uyarı:</strong> ${esc(c.jurisdiction_warning)}</p>
              <a href="${esc(c.source_url)}" target="_blank" rel="noopener">Resmî kaynak ↗</a>
            </article>
          `
            )
            .join("")}
        </div>
      `;
      return;
    }

    if (state.activeTab === "students") {
      const sd = ds.student_deals;
      const actives = (sd.active_deals || []).filter(
        (x) => matchesQuery(x, q) && (!state.studentsTrOnly || x.turkey_eligible === true)
      );
      const traps = (sd.expired_or_trap_deals || []).filter((x) => matchesQuery(x, q));
      el.innerHTML = `
        <div class="filter-bar">
          <label class="fx-check">
            <input type="checkbox" id="students-tr-only" ${state.studentsTrOnly ? "checked" : ""} />
            <span>Sadece Türkiye'ye Uygun Aktif Fırsatlar</span>
          </label>
        </div>
        <h3 class="section-subhead">Aktif Öğrenci Fırsatları (${actives.length})</h3>
        <div class="cards-grid">
          ${actives
            .map((d) => {
              const trBadge =
                d.turkey_eligible === true
                  ? `<span class="badge badge-emerald">TR Uygun</span>`
                  : `<span class="badge badge-amber">Bölge Kontrol</span>`;
              let dlText = "";
              if (d.deadline) {
                const left = daysUntil(d.deadline);
                const cd = left === null ? "" : left >= 0 ? ` (${left} gün kaldı)` : ` (Süresi doldu)`;
                dlText = ` · <strong>Son Tarih:</strong> ${esc(d.deadline)}${esc(cd)}`;
              }
              return `
                <article class="card">
                  <div class="card-head"><h3>${esc(d.program)}</h3>${trBadge}</div>
                  <p><strong>Teklif:</strong> ${esc(d.offer)}</p>
                  <p><strong>Normal Değer:</strong> ${esc(d.normal_value)}${dlText}</p>
                  <p><strong>Doğrulama:</strong> ${esc(d.verification)}</p>
                  <p>${esc(d.notes)}</p>
                  <a href="${esc(d.source_url)}" target="_blank" rel="noopener">Resmî sayfa ↗</a>
                </article>
              `;
            })
            .join("")}
        </div>
        <h3 class="section-subhead">Kapanmış / Bölge Kısıtlı Tuzaklar (${traps.length})</h3>
        <div class="cards-grid">
          ${traps
            .map(
              (t) => `
            <article class="card">
              <div class="card-head"><h3>${esc(t.program)}</h3><span class="badge badge-rose">Kapanmış / Tuzak</span></div>
              <p><strong>Kapanış:</strong> ${esc(t.closed_date || "Sürekli yok")}</p>
              <p>${esc(t.reason)}</p>
            </article>
          `
            )
            .join("")}
        </div>
      `;
      const trChk = document.getElementById("students-tr-only");
      if (trChk) {
        trChk.addEventListener("change", (ev) => {
          state.studentsTrOnly = ev.target.checked;
          renderTabContent();
        });
      }
      return;
    }

    if (state.activeTab === "aggregators") {
      const list = (ds.aggregators.aggregators || []).filter((x) => matchesQuery(x, q));
      el.innerHTML = `
        <div class="cards-grid">
          ${list
            .map(
              (a) => `
            <article class="card">
              <div class="card-head"><h3>${esc(a.name)}</h3><span class="badge badge-cyan">Çoklu Model</span></div>
              <p><strong>Fiyat:</strong> ${esc(a.pricing)}</p>
              <p><strong>Kota:</strong> ${esc(a.quota_unit)}</p>
              <p><strong>Limitler:</strong> ${esc(a.transparency_and_limits)}</p>
              <p><strong>Kime Uygun:</strong> ${esc(a.best_for)}</p>
              <a href="${esc(a.source_url)}" target="_blank" rel="noopener">Resmî site ↗</a>
            </article>
          `
            )
            .join("")}
        </div>
      `;
      return;
    }

    if (state.activeTab === "apis") {
      const freeApis = (ds.free_apis.free_apis || []).filter((x) => matchesQuery(x, q));
      const gws = (ds.gateways_and_hosts.gateways || []).filter((x) => matchesQuery(x, q));
      const hosts = (ds.gateways_and_hosts.open_weight_hosts || []).filter((x) => matchesQuery(x, q));
      el.innerHTML = `
        <h3 class="section-subhead">Ücretsiz Kalıcı API Katmanları</h3>
        <div class="cards-grid">
          ${freeApis
            .map((f) => {
              const trBadge =
                f.trains_on_data === true
                  ? `<span class="badge badge-rose">Eğitim: EVET</span>`
                  : f.trains_on_data === false
                  ? `<span class="badge badge-emerald">Eğitim: Hayır</span>`
                  : `<span class="badge badge-amber">Sağlayıcıya Bağlı</span>`;
              return `
                <article class="card">
                  <div class="card-head"><h3>${esc(f.provider)}</h3>${trBadge}</div>
                  <p><strong>Limit:</strong> ${esc(f.limits)} · <strong>Bağlam:</strong> ${esc(f.context_length)}</p>
                  <p><strong>Modeller:</strong> ${esc((f.models || []).join(", "))}</p>
                  <p>${esc(f.training_notes)}</p>
                  <a href="${esc(f.source_url)}" target="_blank" rel="noopener">Limit &amp; fiyat docs ↗</a>
                </article>
              `;
            })
            .join("")}
        </div>
        <h3 class="section-subhead">API Gateway'ler &amp; Açık Ağırlık Hostları</h3>
        <div class="cards-grid">
          ${gws
            .map(
              (g) => `
            <article class="card">
              <div class="card-head"><h3>${esc(g.name)}</h3><span class="badge badge-cyan">Gateway</span></div>
              <p><strong>Komisyon:</strong> ${esc(g.credit_fee)} · <strong>BYOK:</strong> ${esc(g.byok_fee)}</p>
              <p><strong>ZDR:</strong> ${esc(g.zdr_support)}</p>
              <p>${esc(g.notes)}</p>
              <a href="${esc(g.source_url)}" target="_blank" rel="noopener">Dokümantasyon ↗</a>
            </article>
          `
            )
            .join("")}
          ${hosts
            .map(
              (h) => `
            <article class="card">
              <div class="card-head"><h3>${esc(h.name)}</h3><span class="badge badge-emerald">Açık Ağırlık Host</span></div>
              <p><strong>Öne Çıkan:</strong> ${esc(h.pricing_highlights)}</p>
              <p><strong>Kime Uygun:</strong> ${esc(h.best_for)}</p>
              <a href="${esc(h.source_url)}" target="_blank" rel="noopener">Fiyatlandırma ↗</a>
            </article>
          `
            )
            .join("")}
        </div>
      `;
      return;
    }

    if (state.activeTab === "startups") {
      const progs = (ds.startup_credits.programs || []).filter((x) => matchesQuery(x, q));
      el.innerHTML = `
        <div class="cards-grid">
          ${progs
            .map(
              (p) => `
            <article class="card">
              <div class="card-head">
                <h3>${esc(p.name)}</h3>
                <span class="badge badge-emerald">${p.credits_up_to_usd ? "$" + p.credits_up_to_usd.toLocaleString("en-US") : "Paket"}</span>
              </div>
              <p>${esc(p.summary)}</p>
              <a href="${esc(p.source_url)}" target="_blank" rel="noopener">Başvuru sayfası ↗</a>
            </article>
          `
            )
            .join("")}
        </div>
      `;
      return;
    }

    if (state.activeTab === "local") {
      const loc = ds.local_llms;
      const tiers = (loc.hardware_tiers || []).filter(
        (t) => t.min_memory_gb <= state.vramFilter && matchesQuery(t, q)
      );
      el.innerHTML = `
        <div class="filter-bar">
          <label class="fx-field">
            <span>Donanım Belleğiniz (VRAM / RAM):</span>
            <select id="vram-select">
              <option value="8" ${state.vramFilter === 8 ? "selected" : ""}>8 GB VRAM</option>
              <option value="16" ${state.vramFilter === 16 ? "selected" : ""}>16 GB RAM / VRAM</option>
              <option value="24" ${state.vramFilter === 24 ? "selected" : ""}>24 GB VRAM / 32 GB RAM</option>
              <option value="64" ${state.vramFilter === 64 ? "selected" : ""}>64 GB RAM (Hibrit MoE)</option>
            </select>
          </label>
        </div>
        <div class="cards-grid">
          ${tiers
            .map(
              (t) => `
            <article class="card">
              <div class="card-head"><h3>${esc(t.tier_label)}</h3><span class="badge badge-emerald">Tam Gizlilik</span></div>
              ${t.models
                .map((m) => {
                  const cmd = `ollama run ${m.ollama_tag}`;
                  return `<p><code>${esc(cmd)}</code><button type="button" class="btn-copy" data-copy="${esc(cmd)}">Kopyala</button> (${m.size_gb} GB)<br/>${esc(m.use_case)}</p>`;
                })
                .join("")}
            </article>
          `
            )
            .join("")}
        </div>
        <h3 class="section-subhead">Önerilen Yerel Çıkarım Motorları</h3>
        <div class="cards-grid">
          ${(loc.engines || [])
            .map(
              (e) => `
            <article class="card">
              <div class="card-head"><h3>${esc(e.name)}</h3><span class="badge badge-cyan">${esc(e.platforms)}</span></div>
              <p>${esc(e.best_for)}</p>
              <a href="${esc(e.source_url)}" target="_blank" rel="noopener">Resmî site ↗</a>
            </article>
          `
            )
            .join("")}
        </div>
      `;
      const vramSel = document.getElementById("vram-select");
      if (vramSel) {
        vramSel.addEventListener("change", (ev) => {
          state.vramFilter = Number(ev.target.value);
          renderTabContent();
        });
      }
      wireCopyButtons(el);
      return;
    }

    if (state.activeTab === "openrouter") {
      const all = state.data.openrouter_models || [];
      const filtered = all.filter((m) => {
        if (state.orFreeOnly && !m.is_free) return false;
        if (state.orMinCtx && (m.context_length || 0) < state.orMinCtx) return false;
        if (state.orMaxOut !== null && (m.output_per_1m_usd === null || m.output_per_1m_usd > state.orMaxOut)) {
          return false;
        }
        if (q && !(String(m.id || "").toLowerCase().includes(q) || String(m.name || "").toLowerCase().includes(q))) {
          return false;
        }
        return true;
      });
      const shown = filtered.slice(0, state.orLimit);

      el.innerHTML = `
        <div class="filter-bar">
          <label class="fx-check">
            <input type="checkbox" id="or-free-only" ${state.orFreeOnly ? "checked" : ""} />
            <span>Sadece Ücretsiz (:free)</span>
          </label>
          <label class="fx-field">
            <span>Min. Bağlam</span>
            <select id="or-min-ctx">
              <option value="0" ${state.orMinCtx === 0 ? "selected" : ""}>Tümü</option>
              <option value="128000" ${state.orMinCtx === 128000 ? "selected" : ""}>≥ 128K</option>
              <option value="256000" ${state.orMinCtx === 256000 ? "selected" : ""}>≥ 256K</option>
              <option value="1000000" ${state.orMinCtx === 1000000 ? "selected" : ""}>≥ 1M</option>
            </select>
          </label>
          <label class="fx-field">
            <span>Maks. Çıktı ($/1M)</span>
            <select id="or-max-out">
              <option value="" ${state.orMaxOut === null ? "selected" : ""}>Tümü</option>
              <option value="0.5" ${state.orMaxOut === 0.5 ? "selected" : ""}>≤ $0,50</option>
              <option value="1" ${state.orMaxOut === 1 ? "selected" : ""}>≤ $1,00</option>
              <option value="5" ${state.orMaxOut === 5 ? "selected" : ""}>≤ $5,00</option>
              <option value="15" ${state.orMaxOut === 15 ? "selected" : ""}>≤ $15,00</option>
            </select>
          </label>
          <span class="muted small-note">${filtered.length} / ${all.length} model gösteriliyor</span>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Model ID</th>
                <th>Ad</th>
                <th class="num">Bağlam</th>
                <th class="num">Girdi ($/1M)</th>
                <th class="num">Çıktı ($/1M)</th>
                <th>Durum</th>
              </tr>
            </thead>
            <tbody>
              ${shown
                .map((m) => {
                  const ctx = m.context_length || 0;
                  const ctxStr = ctx >= 1000 ? `${Math.round(ctx / 1000)}K` : String(ctx || "—");
                  const statusBadge = m.is_dynamic
                    ? `<span class="badge badge-amber">Dinamik</span>`
                    : m.is_free
                    ? `<span class="badge badge-emerald">Ücretsiz</span>`
                    : `<span class="badge badge-cyan">Ücretli</span>`;
                  return `
                    <tr>
                      <td><code>${esc(m.id)}</code></td>
                      <td>${esc(m.name)}</td>
                      <td class="num">${esc(ctxStr)}</td>
                      <td class="num">${m.input_per_1m_usd !== null ? fmtUsd(m.input_per_1m_usd, 4) : "—"}</td>
                      <td class="num">${m.output_per_1m_usd !== null ? fmtUsd(m.output_per_1m_usd, 4) : "—"}</td>
                      <td>${statusBadge}</td>
                    </tr>
                  `;
                })
                .join("")}
            </tbody>
          </table>
        </div>
        ${
          filtered.length > shown.length
            ? `<div class="show-more-wrap"><button type="button" id="or-show-more" class="btn-ghost">Daha fazla göster (${filtered.length - shown.length} kalan)</button></div>`
            : ""
        }
      `;

      document.getElementById("or-free-only").addEventListener("change", (ev) => {
        state.orFreeOnly = ev.target.checked;
        state.orLimit = 50;
        renderTabContent();
      });
      document.getElementById("or-min-ctx").addEventListener("change", (ev) => {
        state.orMinCtx = Number(ev.target.value);
        state.orLimit = 50;
        renderTabContent();
      });
      document.getElementById("or-max-out").addEventListener("change", (ev) => {
        state.orMaxOut = ev.target.value === "" ? null : Number(ev.target.value);
        state.orLimit = 50;
        renderTabContent();
      });
      const moreBtn = document.getElementById("or-show-more");
      if (moreBtn) {
        moreBtn.addEventListener("click", () => {
          state.orLimit += 50;
          renderTabContent();
        });
      }
    }
  }

  function renderPlaybook() {
    const strict = state.privacyStrict;
    const profileLabels = {
      indie: "Bireysel Geliştirici",
      student: "Öğrenci",
      startup: "Startup / Ekip",
    };
    const plans = {
      "0": {
        title: "0 TL — Maksimum Ücretsiz & Öğrenci Stack",
        items: [
          "31 Aralık 2026 bitmeden Türkiye öğrencileri için 12 ay ücretsiz Google AI Plus (SheerID).",
          "GitHub Copilot Student (sınırsız tamamlama + 200 AI kredisi/ay; eğitimden muaf) + JetBrains Öğrenci Paketi.",
          strict
            ? "Gizli kodlar için yalnızca yerel Ollama (qwen3.5:9b / devstral-small-2:24b) — Google AI Studio ücretsiz katmanına hassas kod göndermeyin!"
            : "Prototip API için Groq (30 RPM), Cerebras (1M tok/gün) ve Google AI Studio (yalnız hassas olmayan veriler).",
        ],
      },
      "1000": {
        title: "~₺870–₺1.000/ay — Türkiye Kanal Arbitrajı Optimumu",
        items: [
          "App Store üzerinden Claude Pro (₺999,99 — Web'e göre ~₺234/ay avantaj) VEYA Google AI Pro (₺869,99, 5 TB + Antigravity).",
          "Günlük hafif işlerde Groq / OpenRouter :free katmanı ile abonelik 5 saatlik penceresini koruyun.",
        ],
      },
      "30": {
        title: "$20–$40/ay — Görev Başı Maliyet Odaklı Geliştirici Stack",
        items: [
          "GitHub Copilot Pro ($10 — $15 kredi + Claude Code & Codex ajanları; ayarlardan eğitim opt-out yapın).",
          "OpenRouter'a tek seferlik $10 yükleme (günlük 1.000 ücretsiz istek kilidi açılır) + yüksek F/P API modelleri: GPT-6.2 Sol ($1,14/görev), Gemini Helium ($3,80/görev).",
        ],
      },
      "100": {
        title: "$100+/ay — Ağır Ajanik Geliştirme & Kurumsal İzolasyon",
        items: [
          "Web kanalından Claude Max ($100 + KDV ≈ ~₺6.170 — App Store'a göre ~₺830/ay daha ucuz) veya ChatGPT Pro 100.",
          "Kendi sunucunuzda LiteLLM gateway (%0 komisyon) ile ekip bütçe limiti, failover ve tam denetim.",
        ],
      },
    };

    const p = plans[state.budget];
    const items = [...p.items];

    if (state.profile === "student") {
      items.push("Öğrenci bonusu: Azure for Students ($100/yıl, kartsız) + Notion for Education (AI hariç) ekleyin.");
    } else if (state.profile === "startup") {
      items.push("Startup bonusu: Google for Startups Cloud ($350K AI track), Cloudflare ($250K), AWS Activate veya Founders Hub kredilerine başvurun.");
    } else {
      items.push("Bireysel geliştirici: Uzun kodlama sprint'lerinde prompt caching (1.000x'e varan girdi indirimi) ile API faturasını düşürün.");
    }

    if (strict) {
      items.push(
        "Sıkı Gizlilik / ZDR: Hassas verileri OpenAI Private Safety Processing, AWS Bedrock/Vertex AI veya yerel vLLM/Ollama üzerinden çalıştırın; OpenRouter'da provider.only + zdr: true + data_collection: 'deny' açın."
      );
    } else {
      items.push("Toplu açık ağırlık çağrıları için DeepInfra Flex (0,8x) veya Fireworks Batch (%50 indirim) tercih edilebilir.");
    }

    document.getElementById("playbook-result").innerHTML = `
      <h3>${esc(p.title)} <span class="badge badge-cyan" style="margin-left:0.4rem;">${esc(profileLabels[state.profile])}</span>${strict ? ' <span class="badge badge-rose">Sıkı Gizlilik Modu</span>' : ""}</h3>
      <ul>${items.map((i) => `<li>${esc(i)}</li>`).join("")}</ul>
    `;
  }

  function updatePresetChipHighlight() {
    document.querySelectorAll("#fx-presets .chip").forEach((c) => {
      const val = parseFloat(c.dataset.fx);
      c.classList.toggle("active", Math.abs(val - state.fxRate) < 0.01);
    });
  }

  function wireEvents() {
    document.getElementById("theme-toggle").addEventListener("click", () => {
      const cur = document.documentElement.getAttribute("data-theme") || "dark";
      applyTheme(cur === "dark" ? "light" : "dark");
    });

    document.getElementById("bench-search").addEventListener("input", (e) => {
      state.benchQuery = e.target.value;
      renderBenchmarks();
    });
    document.getElementById("bench-provider").addEventListener("change", (e) => {
      state.benchProvider = e.target.value;
      renderBenchmarks();
    });
    document.getElementById("bench-min-aa").addEventListener("change", (e) => {
      state.benchMinAa = Number(e.target.value);
      renderBenchmarks();
    });
    document.getElementById("bench-sort").addEventListener("change", (e) => {
      state.benchSort = e.target.value;
      renderBenchmarks();
      syncUrlState();
    });
    document.getElementById("bench-view-toggle").addEventListener("click", (e) => {
      const btn = e.target.closest(".pill");
      if (!btn) return;
      document.querySelectorAll("#bench-view-toggle .pill").forEach((b) => {
        b.classList.remove("active");
        b.setAttribute("aria-selected", "false");
      });
      btn.classList.add("active");
      btn.setAttribute("aria-selected", "true");
      state.benchView = btn.dataset.view;
      renderBenchmarks();
    });
    document.getElementById("bench-csv").addEventListener("click", () => {
      downloadCsv(
        "ai-fp-radar-benchmarks.csv",
        ["Model", "Sağlayıcı", "AA Kalite", "Girdi $/1M", "Çıktı $/1M", "Görev Başı $", "F/P Skoru", "Pareto"],
        lastBenchRows.map((r) => [
          r.model,
          r.provider,
          r.aa_index,
          r.input_per_1m_usd ?? "",
          r.output_per_1m_usd ?? "",
          r.cost_per_task_usd,
          r.fp_score,
          r.is_pareto_optimal ? "Evet" : "Hayır",
        ])
      );
    });

    // Simulator controls
    document.getElementById("sim-requests").addEventListener("input", (e) => {
      const v = parseInt(e.target.value, 10);
      if (v > 0) {
        state.simRequests = v;
        renderSimulator();
      }
    });
    document.getElementById("sim-in-tokens").addEventListener("input", (e) => {
      const v = parseInt(e.target.value, 10);
      if (v > 0) {
        state.simInTokens = v;
        renderSimulator();
      }
    });
    document.getElementById("sim-out-tokens").addEventListener("input", (e) => {
      const v = parseInt(e.target.value, 10);
      if (v > 0) {
        state.simOutTokens = v;
        renderSimulator();
      }
    });
    document.getElementById("sim-cache-hit").addEventListener("input", (e) => {
      const pct = parseInt(e.target.value, 10);
      state.simCacheHit = pct / 100;
      document.getElementById("sim-cache-label").textContent = `%${pct}`;
      renderSimulator();
    });

    // Arbitrage controls
    const fxInput = document.getElementById("fx-rate");
    const fxVat = document.getElementById("fx-vat");
    fxInput.addEventListener("input", (e) => {
      const v = parseFloat(e.target.value);
      if (v > 0) {
        state.fxRate = v;
        updatePresetChipHighlight();
        renderArbitrage();
        renderSimulator();
        syncUrlState();
      }
    });
    document.getElementById("fx-presets").addEventListener("click", (e) => {
      const chip = e.target.closest(".chip");
      if (!chip) return;
      state.fxRate = parseFloat(chip.dataset.fx);
      fxInput.value = state.fxRate;
      updatePresetChipHighlight();
      renderArbitrage();
      renderSimulator();
      syncUrlState();
    });
    fxVat.addEventListener("change", (e) => {
      state.useVat = e.target.checked;
      renderArbitrage();
    });
    document.getElementById("fx-reset").addEventListener("click", () => {
      state.fxRate = state.data.datasets.subscriptions.reference_fx.rate;
      state.useVat = true;
      fxInput.value = state.fxRate;
      fxVat.checked = true;
      updatePresetChipHighlight();
      renderArbitrage();
      renderSimulator();
      syncUrlState();
    });
    document.getElementById("arb-csv").addEventListener("click", () => {
      downloadCsv(
        "ai-fp-radar-arbitrage.csv",
        ["Plan", "Sağlayıcı", "ABD Web $", "Web TR TL", "Yerel TL", "Kanal", "Başabaş Kur", "Avantaj"],
        lastArbRows.map((r) => [
          r.s.plan,
          r.s.provider,
          r.s.us_web_usd ?? "",
          r.webTry ?? "",
          r.localTry ?? "",
          r.s.local_channel_name ?? "",
          r.breakEvenFx !== null ? r.breakEvenFx.toFixed(2) : "",
          r.advText,
        ])
      );
    });

    // Catalog search & tabs
    document.getElementById("catalog-search").addEventListener("input", (e) => {
      state.catalogQuery = e.target.value;
      renderTabContent();
    });
    document.getElementById("catalog-tabs").addEventListener("click", (e) => {
      const btn = e.target.closest(".tab");
      if (!btn) return;
      setActiveTab(btn.dataset.tab);
      syncUrlState();
    });

    // Playbook
    document.getElementById("budget-pills").addEventListener("click", (e) => {
      const btn = e.target.closest(".pill");
      if (!btn) return;
      document.querySelectorAll("#budget-pills .pill").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.budget = btn.dataset.budget;
      renderPlaybook();
    });
    document.getElementById("profile-pills").addEventListener("click", (e) => {
      const btn = e.target.closest(".pill");
      if (!btn) return;
      document.querySelectorAll("#profile-pills .pill").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.profile = btn.dataset.profile;
      renderPlaybook();
    });
    document.getElementById("privacy-strict").addEventListener("change", (e) => {
      state.privacyStrict = e.target.checked;
      renderPlaybook();
    });

    // Keyboard shortcut '/' -> focus search
    document.addEventListener("keydown", (e) => {
      if (e.key !== "/" || e.ctrlKey || e.metaKey || e.altKey) return;
      const tag = (document.activeElement && document.activeElement.tagName) || "";
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
      e.preventDefault();
      const explorerRect = document.getElementById("explorer").getBoundingClientRect();
      const target =
        explorerRect.top < window.innerHeight * 0.5
          ? document.getElementById("catalog-search")
          : document.getElementById("bench-search");
      target.focus();
    });
  }

  function setActiveTab(tab) {
    if (!VALID_TABS.has(tab)) return;
    state.activeTab = tab;
    document.querySelectorAll("#catalog-tabs .tab").forEach((b) => {
      const active = b.dataset.tab === tab;
      b.classList.toggle("active", active);
      b.setAttribute("aria-selected", active ? "true" : "false");
    });
    renderTabContent();
  }

  function readUrlState(defaultFx) {
    const params = new URLSearchParams(window.location.search);
    const fxParam = parseFloat(params.get("fx") || "");
    state.fxRate = fxParam > 0 ? fxParam : defaultFx;
    const tabParam = params.get("tab") || "";
    if (VALID_TABS.has(tabParam)) state.activeTab = tabParam;
    const sortParam = params.get("sort") || "";
    if (VALID_SORTS.has(sortParam)) state.benchSort = sortParam;
  }

  async function init() {
    initTheme();
    try {
      state.data = await loadData();
      const fx = state.data.datasets.subscriptions.reference_fx;
      readUrlState(fx.rate);

      document.getElementById("fx-rate").value = state.fxRate;
      document.getElementById("bench-sort").value = state.benchSort;
      document.getElementById("last-checked-badge").textContent =
        "Doğrulama: " + state.data.datasets.subscriptions.checked_at;
      document.getElementById("footer-meta").textContent =
        "Paket üretimi: " + state.data.generated_at.slice(0, 10);

      populateProviderDropdown();
      renderTabCounts();
      updatePresetChipHighlight();
      wireEvents();
      renderAlerts();
      renderKpis();
      renderBenchmarks();
      renderSimulator();
      renderArbitrage();
      setActiveTab(state.activeTab);
      renderPlaybook();
    } catch (err) {
      document.body.innerHTML = `<main class="container" style="padding:3rem 0;"><h1>Veri Yükleme Hatası</h1><p>${esc(err.message)}</p></main>`;
    }
  }

  init();
})();
