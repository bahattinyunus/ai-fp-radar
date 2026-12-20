(function () {
  "use strict";

  const state = {
    data: null,
    activeTab: "privacy",
    catalogQuery: "",
    benchQuery: "",
    benchSort: "fp",
    fxRate: 51.42,
    useVat: true,
    budget: "0",
    privacyStrict: false,
    vramFilter: 16,
  };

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

  function fmtUsd(val) {
    if (val === null || val === undefined || Number.isNaN(val)) return "—";
    return "$" + Number(val).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 4 });
  }

  async function loadData() {
    if (window.RADAR_DATA) {
      return window.RADAR_DATA;
    }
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
        cards.push(`
          <div class="alert-card">
            <span class="alert-title">⏰ SON TARİH: ${esc(d.deadline)} — ${esc(d.program)}</span>
            <span class="alert-desc">${esc(d.offer)} (Normal: ${esc(d.normal_value)})</span>
          </div>
        `);
      }
    }
    for (const ev of deals.critical_price_events || []) {
      cards.push(`
        <div class="alert-card danger">
          <span class="alert-title">⚡ KRİTİK FİYAT DEĞİŞİKLİĞİ: ${esc(ev.date)}</span>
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
        sub: topFp ? `${topFp.model} ($${topFp.cost_per_task_usd}/görev)` : "",
      },
      {
        label: "TR Aktif Öğrenci Fırsatı",
        val: trStudentCount,
        sub: `+${(ds.student_deals.expired_or_trap_deals || []).length} kapanmış/tuzak kayıtlı`,
      },
      {
        label: "Ücretsiz Kalıcı API",
        val: (ds.free_apis.free_apis || []).length,
        sub: snap ? `OpenRouter: ${snap.total_models} model (${snap.free_models_count} free)` : "Kartsız erişim seçenekleri",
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

  function renderBenchmarks() {
    const bench = state.data.datasets.benchmarks;
    const q = state.benchQuery.trim().toLowerCase();
    let rows = (bench.models || []).filter(
      (m) => !q || m.model.toLowerCase().includes(q) || m.provider.toLowerCase().includes(q)
    );

    if (state.benchSort === "quality") {
      rows.sort((a, b) => b.aa_index - a.aa_index);
    } else if (state.benchSort === "cost") {
      rows.sort((a, b) => a.cost_per_task_usd - b.cost_per_task_usd);
    } else {
      rows.sort((a, b) => (b.fp_score || 0) - (a.fp_score || 0));
    }

    const topChart = rows.slice(0, 7);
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
            <span class="bar-label" title="${esc(r.model)}">${esc(r.model)}</span>
            <div class="bar-track"><div class="bar-fill" style="width:${pct}%"></div></div>
            <span class="bar-meta">${esc(label)}</span>
          </div>
        `;
      })
      .join("");

    document.getElementById("bench-tbody").innerHTML = rows
      .map((r) => {
        const io =
          r.input_per_1m_usd !== null
            ? `$${r.input_per_1m_usd.toFixed(2)} / $${r.output_per_1m_usd.toFixed(2)}`
            : "Açık / 3. parti";
        return `
          <tr>
            <td><strong>${esc(r.model)}</strong></td>
            <td>${esc(r.provider)}</td>
            <td class="num"><span class="badge badge-cyan">${esc(r.aa_index)}</span></td>
            <td class="num">${esc(io)}</td>
            <td class="num"><strong>${fmtUsd(r.cost_per_task_usd)}</strong></td>
            <td class="num"><span class="badge badge-emerald">${esc(r.fp_score)}</span></td>
            <td>${esc(r.pricing_note)}</td>
          </tr>
        `;
      })
      .join("");

    document.getElementById("bench-cache-note").textContent = bench.cache_note || "";
  }

  function renderArbitrage() {
    const subs = state.data.datasets.subscriptions.subscriptions || [];
    const vatMult = state.useVat ? 1.2 : 1.0;

    document.getElementById("arb-tbody").innerHTML = subs
      .map((s) => {
        let webUsd = null;
        if (s.plan === "ChatGPT Go") {
          webUsd = 6.0;
        } else if (s.us_web_usd !== null && s.us_web_usd !== undefined) {
          webUsd = s.us_web_usd * vatMult;
        }
        const webTry = webUsd !== null ? Math.round(webUsd * state.fxRate) : null;
        const localTry = s.tr_store_or_local_try;

        let badge = `<span class="badge badge-cyan">${esc(s.cheaper_channel)}</span>`;
        if (webTry !== null && localTry !== null) {
          const diff = webTry - localTry;
          if (diff > 15) {
            badge = `<span class="badge badge-emerald">App Store ~${fmtTry(diff)} ucuz</span>`;
          } else if (diff < -15) {
            badge = `<span class="badge badge-amber">Web ~${fmtTry(Math.abs(diff))} ucuz</span>`;
          } else {
            badge = `<span class="badge badge-cyan">Neredeyse eşit</span>`;
          }
        }

        return `
          <tr>
            <td><strong>${esc(s.plan)}</strong><br/><span class="muted">${esc(s.provider)}</span></td>
            <td class="num">${s.us_web_usd !== null ? "$" + s.us_web_usd : "Yerel TL"}</td>
            <td class="num">${webTry !== null ? fmtTry(webTry) : "—"}</td>
            <td class="num"><strong>${localTry !== null ? fmtTry(localTry) : "—"}</strong></td>
            <td>${badge}</td>
            <td>${esc(s.notes)}</td>
          </tr>
        `;
      })
      .join("");
  }

  function matchesQuery(obj, q) {
    if (!q) return true;
    return JSON.stringify(obj).toLowerCase().includes(q);
  }

  function renderTabContent() {
    const el = document.getElementById("tab-content");
    const ds = state.data.datasets;
    const q = state.catalogQuery.trim().toLowerCase();

    if (state.activeTab === "privacy") {
      const pm = ds.privacy_matrix;
      const items = (pm.services || []).filter((s) => matchesQuery(s, q));
      el.innerHTML = `
        <div class="alert-card danger" style="margin-bottom:1rem;">
          <span class="alert-title">🛡️ Altın Gizlilik Kuralı</span>
          <span class="alert-desc">${esc(pm.golden_rule)}</span>
        </div>
        <div class="cards-grid">
          ${items
            .map((s) => {
              const highRisk = /KRİTİK|Çin|eğitimde kullanılabilir|opt-out/i.test(
                s.default_training_or_risk + s.jurisdiction
              );
              const isLocal = /lokal|yerel/i.test(s.jurisdiction);
              const badgeCls = isLocal ? "badge-emerald" : highRisk ? "badge-rose" : "badge-amber";
              return `
                <article class="card">
                  <div class="card-head">
                    <h3>${esc(s.service)}</h3>
                    <span class="badge ${badgeCls}">${esc(s.jurisdiction)}</span>
                  </div>
                  <p><strong>Eğitim / Risk:</strong> ${esc(s.default_training_or_risk)}</p>
                  <p><strong>ZDR İstisnaları:</strong> ${esc(s.zdr_exceptions)}</p>
                  <p><strong>Önlem:</strong> ${esc(s.mitigation)}</p>
                </article>
              `;
            })
            .join("")}
        </div>
      `;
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
      const actives = (sd.active_deals || []).filter((x) => matchesQuery(x, q));
      const traps = (sd.expired_or_trap_deals || []).filter((x) => matchesQuery(x, q));
      el.innerHTML = `
        <h3 class="section-subhead">Aktif Öğrenci Fırsatları (${actives.length})</h3>
        <div class="cards-grid">
          ${actives
            .map((d) => {
              const trBadge =
                d.turkey_eligible === true
                  ? `<span class="badge badge-emerald">TR Uygun</span>`
                  : `<span class="badge badge-amber">Bölge Kontrol</span>`;
              return `
                <article class="card">
                  <div class="card-head"><h3>${esc(d.program)}</h3>${trBadge}</div>
                  <p><strong>Teklif:</strong> ${esc(d.offer)}</p>
                  <p><strong>Normal Değer:</strong> ${esc(d.normal_value)} ${d.deadline ? `· <strong>Son Tarih:</strong> ${esc(d.deadline)}` : ""}</p>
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
      return;
    }

    if (state.activeTab === "aggregators") {
      const ag = ds.aggregators;
      const list = (ag.aggregators || []).filter((x) => matchesQuery(x, q));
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
        <div class="controls-row" style="margin-bottom:1rem;">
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
                .map(
                  (m) =>
                    `<p><code>ollama run ${esc(m.ollama_tag)}</code> (${m.size_gb} GB)<br/>${esc(m.use_case)}</p>`
                )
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
    }
  }

  function renderPlaybook() {
    const strict = state.privacyStrict;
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
          "Günlük hafif işlerde Groq / OpenRouter free katmanı ile abonelik 5 saatlik penceresini koruyun.",
          strict
            ? "Kurumsal/gizli repo işlerinde yerel Ollama veya Cloud Billing bağlı ücretli API + ZDR tercih edin."
            : "Öğrenciyseniz üstüne GitHub Copilot Student'ı ücretsiz ekleyerek çift ajan akışı kurun.",
        ],
      },
      "30": {
        title: "$20–$40/ay — Görev Başı Maliyet Odaklı Geliştirici Stack",
        items: [
          "GitHub Copilot Pro ($10 — $15 kredi + Claude Code & Codex ajanları; ayarlardan eğitim opt-out yapın).",
          "OpenRouter'a tek seferlik $10 yükleme (günlük 1.000 ücretsiz istek kilidi açılır) + yüksek F/P API modelleri: GPT-6.2 Sol ($1,14/görev), Gemini Helium ($3,80/görev).",
          strict
            ? "OpenRouter'da provider.only + zdr: true + data_collection: 'deny' zorunlu açın; Çin merkezli uçları kara listeye alın."
            : "Toplu açık ağırlık çağrıları için DeepInfra Flex (0,8x) veya Fireworks Batch (%50 indirim).",
        ],
      },
      "100": {
        title: "$100+/ay — Ağır Ajanik Geliştirme & Kurumsal İzolasyon",
        items: [
          "Web kanalından Claude Max ($100 + KDV ≈ ~₺6.170 — App Store'a göre ~₺830/ay daha ucuz) veya ChatGPT Pro 100.",
          "Kendi sunucunuzda LiteLLM gateway (%0 komisyon) ile ekip bütçe limiti, failover ve tam denetim.",
          strict
            ? "OpenAI Private Safety Processing (ZDR) / AWS Bedrock / Vertex AI + tamamen gizli veriler için 24–64 GB donanımda yerel vLLM/Ollama."
            : "Uzun kodlama sprint'lerinde prompt caching (1.000x'e varan girdi indirimi) ile API faturasını düşürün.",
        ],
      },
    };

    const p = plans[state.budget];
    document.getElementById("playbook-result").innerHTML = `
      <h3>${esc(p.title)} ${strict ? '<span class="badge badge-rose" style="margin-left:0.5rem;">Sıkı Gizlilik Modu</span>' : ""}</h3>
      <ul>${p.items.map((i) => `<li>${esc(i)}</li>`).join("")}</ul>
    `;
  }

  function wireEvents() {
    document.getElementById("bench-search").addEventListener("input", (e) => {
      state.benchQuery = e.target.value;
      renderBenchmarks();
    });
    document.getElementById("bench-sort").addEventListener("change", (e) => {
      state.benchSort = e.target.value;
      renderBenchmarks();
    });

    const fxInput = document.getElementById("fx-rate");
    const fxVat = document.getElementById("fx-vat");
    fxInput.addEventListener("input", (e) => {
      const v = parseFloat(e.target.value);
      if (v > 0) {
        state.fxRate = v;
        renderArbitrage();
      }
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
      renderArbitrage();
    });

    document.getElementById("catalog-search").addEventListener("input", (e) => {
      state.catalogQuery = e.target.value;
      renderTabContent();
    });

    document.getElementById("catalog-tabs").addEventListener("click", (e) => {
      const btn = e.target.closest(".tab");
      if (!btn) return;
      document.querySelectorAll("#catalog-tabs .tab").forEach((b) => {
        b.classList.remove("active");
        b.setAttribute("aria-selected", "false");
      });
      btn.classList.add("active");
      btn.setAttribute("aria-selected", "true");
      state.activeTab = btn.dataset.tab;
      renderTabContent();
    });

    document.getElementById("budget-pills").addEventListener("click", (e) => {
      const btn = e.target.closest(".pill");
      if (!btn) return;
      document.querySelectorAll("#budget-pills .pill").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.budget = btn.dataset.budget;
      renderPlaybook();
    });

    document.getElementById("privacy-strict").addEventListener("change", (e) => {
      state.privacyStrict = e.target.checked;
      renderPlaybook();
    });
  }

  async function init() {
    try {
      state.data = await loadData();
      const fx = state.data.datasets.subscriptions.reference_fx;
      state.fxRate = fx.rate;
      document.getElementById("fx-rate").value = fx.rate;
      document.getElementById("last-checked-badge").textContent =
        "Doğrulama: " + state.data.datasets.subscriptions.checked_at;
      document.getElementById("footer-meta").textContent =
        "Paket üretimi: " + state.data.generated_at.slice(0, 10);

      wireEvents();
      renderAlerts();
      renderKpis();
      renderBenchmarks();
      renderArbitrage();
      renderTabContent();
      renderPlaybook();
    } catch (err) {
      document.body.innerHTML = `<main class="container" style="padding:3rem 0;"><h1>Veri Yükleme Hatası</h1><p>${esc(err.message)}</p></main>`;
    }
  }

  init();
})();
