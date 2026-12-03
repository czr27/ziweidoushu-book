/* 紫微斗数快查 — UI 只负责呈现，数据全部来自 data/*.json */

const DATA = {
  meta: null,
  nav: null,
  stars: null,
  palaces: null,
  calculation: null,
  sihua: null,
  patterns: null,
  sources: null,
  starInitials: null,
  guides: null,
};

const state = {
  view: "overview",
  starId: null,
  query: "",
  route: "",
};

const $ = (sel, root = document) => root.querySelector(sel);

/** Pyto WKWebView loadHTMLString：改 location.hash（尤其带 /）会整页失效，改用内存路由 */
function isEmbeddedApp() {
  return typeof window !== "undefined" && !!window.__ZW_DATA;
}

/** loadHTMLString(baseURL=null) 下 sessionStorage 常抛 SecurityError，必须兜底 */
function storageGet(key) {
  try {
    return sessionStorage.getItem(key);
  } catch (e) {
    try {
      return window.__zwMemStore && window.__zwMemStore[key];
    } catch (e2) {
      return null;
    }
  }
}

function storageSet(key, val) {
  try {
    sessionStorage.setItem(key, val);
    return;
  } catch (e) {}
  try {
    if (!window.__zwMemStore) window.__zwMemStore = {};
    window.__zwMemStore[key] = val;
  } catch (e2) {}
}

/** 持久存储（按宫快查存档）；失败则退回内存 */
function persistGet(key) {
  try {
    return localStorage.getItem(key);
  } catch (e) {}
  return storageGet(key);
}

function persistSet(key, val) {
  try {
    localStorage.setItem(key, val);
    return;
  } catch (e) {}
  storageSet(key, val);
}

function bridgeCall(cmd, payload) {
  return new Promise((resolve) => {
    const id = String(Date.now()) + "-" + Math.random().toString(16).slice(2);
    if (!window.__bridgePending) window.__bridgePending = {};
    window.__bridgePending[id] = { resolve };
    const body = Object.assign({ cmd, id }, payload || {});
    try {
      if (window.webkit && webkit.messageHandlers && webkit.messageHandlers.zwbridge) {
        webkit.messageHandlers.zwbridge.postMessage(body);
      } else {
        resolve({ ok: false, error: "bridge 不可用" });
      }
    } catch (e) {
      resolve({ ok: false, error: String(e) });
    }
    setTimeout(() => {
      if (window.__bridgePending && window.__bridgePending[id]) {
        delete window.__bridgePending[id];
        resolve({ ok: false, error: "超时" });
      }
    }, 30000);
  });
}

if (typeof window !== "undefined") {
  window.__bridgeReply = function (id, result) {
    const p = window.__bridgePending && window.__bridgePending[id];
    if (!p) return;
    delete window.__bridgePending[id];
    try {
      p.resolve(result);
    } catch (e) {}
  };
}

async function loadJSON(path) {
  // Pyto 内嵌页：Python 注入 window.__ZW_DATA，避免 WKWebView 相对路径 fetch 失败
  const boot = typeof window !== "undefined" ? window.__ZW_DATA : null;
  if (boot && Object.prototype.hasOwnProperty.call(boot, path)) {
    return boot[path];
  }
  if (
    typeof window !== "undefined" &&
    window.webkit &&
    webkit.messageHandlers &&
    webkit.messageHandlers.zwbridge
  ) {
    const res = await bridgeCall("load_json", { path });
    if (res && res.ok) return res.data;
    throw new Error((res && res.error) || `无法加载 ${path}`);
  }
  const res = await fetch(path);
  if (!res.ok) throw new Error(`无法加载 ${path}`);
  return res.json();
}

async function boot() {
  try {
    const [meta, nav, stars, palaces, calculation, sihua, patterns, sources, starInitials, guides] = await Promise.all([
      loadJSON("data/meta.json"),
      loadJSON("data/nav.json"),
      loadJSON("data/stars.json"),
      loadJSON("data/palaces.json"),
      loadJSON("data/calculation.json"),
      loadJSON("data/sihua.json"),
      loadJSON("data/patterns.json"),
      loadJSON("data/sources.json"),
      loadJSON("data/star_initials.json"),
      loadJSON("data/guides.json"),
    ]);
    Object.assign(DATA, { meta, nav, stars, palaces, calculation, sihua, patterns, sources, starInitials, guides });
    renderNav();
    bindGlobal();
    if (isEmbeddedApp()) {
      showOverview();
    } else {
      const hash = location.hash.replace(/^#/, "");
      if (hash) navigateFromHash(hash);
      else showOverview();
    }
  } catch (err) {
    $("#app").innerHTML = `<div class="card empty">加载失败：${err.message}<br>请用本地静态服务器打开（勿直接用 file://）。</div>`;
  }
}

function starById(id) {
  return DATA.stars.stars.find((s) => s.id === id);
}

function sourceLabel(id) {
  const s = DATA.sources.sources.find((x) => x.id === id);
  return s ? `${s.type} · ${s.work}` : id;
}

function scrollPageTop() {
  try {
    window.scrollTo({ top: 0, left: 0, behavior: "smooth" });
  } catch (e) {
    try {
      window.scrollTo(0, 0);
    } catch (e2) {}
  }
  try {
    document.documentElement.scrollTop = 0;
    document.body.scrollTop = 0;
  } catch (e3) {}
  const main = $("#content");
  if (main) {
    try {
      main.scrollTop = 0;
    } catch (e4) {}
  }
}

function renderNav() {
  const nav = $("#nav");
  const parts = [];

  for (const section of DATA.nav.sections) {
    if (section.type === "page") {
      parts.push(`
        <div class="nav-section">
          <div class="nav-label">${section.title}</div>
          <button class="linkish" data-view="${section.id}">${section.title}</button>
        </div>`);
      continue;
    }

    if (section.items) {
      parts.push(`<div class="nav-section"><div class="nav-label">${section.title}</div>`);
      for (const item of section.items) {
        parts.push(`<button class="linkish" data-view="${item.id}">${item.title}</button>`);
      }
      parts.push(`</div>`);
      continue;
    }

    if (section.children) {
      parts.push(`<details class="nav-section" open><summary>${section.title}</summary>`);
      for (const child of section.children) {
        parts.push(`<div class="sub"><div class="sub-title">${child.title}</div>`);
        for (const sid of child.starIds) {
          const st = starById(sid);
          if (!st) continue;
          parts.push(`<button class="linkish" data-star="${sid}">${st.name}</button>`);
        }
        parts.push(`</div>`);
      }
      parts.push(`</details>`);
      continue;
    }

    if (section.starIds) {
      parts.push(`<details class="nav-section" open><summary>${section.title}</summary>`);
      for (const sid of section.starIds) {
        const st = starById(sid);
        if (!st) continue;
        parts.push(`<button class="linkish" data-star="${sid}">${st.name}</button>`);
      }
      if (section.extra === "sihua-table") {
        parts.push(`<button class="linkish" data-view="sihua-table">生年四化表</button>`);
      }
      parts.push(`</details>`);
    }
  }

  nav.innerHTML = parts.join("");
}

function bindGlobal() {
  let navLockAt = 0;
  const onNavActivate = (e) => {
    const t = e.target;
    if (!t || !t.closest) return;
    const btn = t.closest("[data-star],[data-view]");
    if (!btn || !$("#nav").contains(btn)) return;
    const now = Date.now();
    if (now - navLockAt < 450) return;
    navLockAt = now;
    if (e && e.preventDefault) e.preventDefault();
    if (e && e.stopPropagation) e.stopPropagation();
    const sid = btn.getAttribute("data-star");
    const view = btn.getAttribute("data-view");
    try {
      if (sid) showStar(sid);
      else if (view) showView(view);
    } catch (err) {
      const box = $("#content");
      if (box) {
        box.innerHTML = `<div class="card empty">打开失败：${String(err && err.message ? err.message : err)}</div>`;
      }
    }
    closeMobileNav();
  };
  // click + touchend：WKWebView 内嵌页上部分机型 click 不可靠
  $("#nav").addEventListener("click", onNavActivate);
  $("#nav").addEventListener(
    "touchend",
    (e) => {
      const t = e.target;
      if (!t || !t.closest) return;
      if (!t.closest("[data-star],[data-view]")) return;
      onNavActivate(e);
    },
    { passive: false }
  );

  $("#search").addEventListener("input", (e) => {
    state.query = e.target.value.trim();
    filterNav();
  });

  $("#mobileToggle").addEventListener("click", () => {
    $("#sidebar").classList.toggle("open");
  });

  if (!isEmbeddedApp()) {
    window.addEventListener("hashchange", () => {
      navigateFromHash(location.hash.replace(/^#/, ""));
    });
  }
}

function filterNav() {
  const q = state.query.toLowerCase();
  $("#nav").querySelectorAll("[data-star]").forEach((btn) => {
    const st = starById(btn.getAttribute("data-star"));
    if (!st) {
      btn.style.display = "none";
      return;
    }
    const hit = !q || st.name.includes(q) || st.group.includes(q) || (st.subgroup || "").includes(q);
    btn.style.display = hit ? "" : "none";
  });
}

function setActiveNav() {
  $("#nav").querySelectorAll(".linkish").forEach((el) => {
    const sid = el.getAttribute("data-star");
    const view = el.getAttribute("data-view");
    const on =
      (sid && sid === state.starId) ||
      (view && view === state.view && !state.starId);
    el.classList.toggle("active", Boolean(on));
  });
}

function navigateFromHash(hash) {
  if (!hash) return showOverview();
  if (hash.startsWith("star/")) return showStar(hash.slice(5));
  return showView(hash);
}

function setHash(h) {
  state.route = h || "";
  // 内嵌 WKWebView 禁止写 hash，否则点星后页面空白/无法跳转
  if (isEmbeddedApp()) return;
  if (location.hash.replace(/^#/, "") !== h) location.hash = h;
}

function showOverview() {
  state.view = "overview";
  state.starId = null;
  setHash("overview");
  setActiveNav();
  $("#content").innerHTML = `
    <section class="hero">
      <div class="brand-mark">ZIWEI QUICKREF</div>
      <h2>${DATA.meta.title}</h2>
      <p>${DATA.meta.description}</p>
      <div class="toolbar">
        <button class="chip" data-jump="calculation">星曜推算</button>
        <button class="chip" data-jump="palaces">十二宫方位脏腑</button>
        <button class="chip" data-jump="palace-guide">宫位概括</button>
        <button class="chip" data-jump="luck-guide">大运流年</button>
        <button class="chip" data-jump="feixing-guide">飞星四化</button>
        <button class="chip" data-jump="star/ziwei">从紫微开始</button>
        <button class="chip" data-jump="sihua-table">生年四化表</button>
        <button class="chip" data-jump="patterns">特殊成格</button>
        <button class="chip" data-jump="palace-query">按宫快查</button>
      </div>
    </section>
    <div class="card prose">
      <h3>用法说明</h3>
      <p>左侧目录按<strong>传统分类</strong>浏览星曜：十四正曜（北斗紫微系 / 南斗天府系）、六吉曜、六煞曜、禄马（禄存·天马）、四化曜、杂曜。亦可用「按宫快查」选定宫位与星曜（亮度/四化可选）汇总批语。</p>
      <p>「星曜推算」按你提供的表格分组（十四主星、生年天干系、月系、时系、火铃、三台八座），便于对照安星参数。</p>
      <p>每颗星包含：性质特征、十二宫影响（含条件与三方四正等对他宫影响）、四化、庙旺与落陷区别，并标注古籍 / 倪海厦依据。</p>
      <p class="muted">数据目录 <code>data/</code> 可被其他程序直接复用；本页 UI 不内嵌断语原文。</p>
    </div>
    <div class="card">
      <h3>文献依据</h3>
      <ul class="list">
        ${DATA.sources.sources.map((s) => `<li><strong>${s.work}</strong>（${s.type}）— ${s.use}</li>`).join("")}
      </ul>
      <p class="muted">${DATA.sources.citationPolicy}</p>
    </div>`;
  $("#content").querySelectorAll("[data-jump]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const j = btn.dataset.jump;
      if (j.startsWith("star/")) showStar(j.slice(5));
      else showView(j);
    });
  });
}

function showView(view) {
  state.starId = null;
  state.view = view;
  setHash(view);
  setActiveNav();
  if (view === "overview") return showOverview();
  if (view === "sanfang-sizheng") return renderSanfang();
  if (view === "calculation") return renderCalculation();
  if (view === "palaces") return renderPalaces();
  if (view === "palace-guide") return renderPalaceGuide();
  if (view === "luck-guide") return renderLuckGuide();
  if (view === "feixing-guide") return renderFeixingGuide();
  if (view === "sihua-table") return renderSihuaTable();
  if (view === "patterns") return renderPatterns();
  if (view === "palace-query") return showPalaceQuery();
  showOverview();
}

function renderPalaceGuide() {
  const g = DATA.guides && DATA.guides.palaceGuide;
  if (!g) {
    $("#content").innerHTML = `<div class="card empty">缺少 guides.json</div>`;
    return;
  }
  const blocks = (g.entries || [])
    .map(
      (e) => `<div class="card">
      <h3>${e.name}</h3>
      <p class="prose">${e.summary || ""}</p>
      ${
        e.points && e.points.length
          ? `<ul class="list">${e.points.map((p) => `<li>${p}</li>`).join("")}</ul>`
          : ""
      }
      ${
        e.sources && e.sources.length
          ? `<p class="sources">依据：${e.sources.map(sourceLabel).join("；")}</p>`
          : ""
      }
    </div>`
    )
    .join("");
  $("#content").innerHTML = `
    <section class="hero">
      <h2>${g.title}</h2>
      <p>${g.note || ""}</p>
    </section>
    ${blocks}`;
}

function renderLuckGuide() {
  const g = DATA.guides && DATA.guides.luckGuide;
  if (!g) {
    $("#content").innerHTML = `<div class="card empty">缺少 guides.json</div>`;
    return;
  }
  const blocks = (g.sections || [])
    .map(
      (s) => `<div class="card">
      <h3>${s.name}</h3>
      <p class="prose">${s.body || ""}</p>
      ${
        s.points && s.points.length
          ? `<ul class="list">${s.points.map((p) => `<li>${p}</li>`).join("")}</ul>`
          : ""
      }
    </div>`
    )
    .join("");
  $("#content").innerHTML = `
    <section class="hero">
      <h2>${g.title}</h2>
      <p>${g.note || ""}</p>
    </section>
    ${blocks}
    ${
      g.sources && g.sources.length
        ? `<p class="sources">依据：${g.sources.map(sourceLabel).join("；")}</p>`
        : ""
    }`;
}

function renderFeixingGuide() {
  const g = DATA.guides && DATA.guides.feixingGuide;
  if (!g) {
    $("#content").innerHTML = `<div class="card empty">缺少 guides.json</div>`;
    return;
  }
  const blocks = (g.sections || [])
    .map(
      (s) => `<div class="card">
      <h3>${s.name}</h3>
      <p class="prose">${s.body || ""}</p>
      ${
        s.points && s.points.length
          ? `<ul class="list">${s.points.map((p) => `<li>${p}</li>`).join("")}</ul>`
          : ""
      }
    </div>`
    )
    .join("");
  $("#content").innerHTML = `
    <section class="hero">
      <h2>${g.title}</h2>
      <p>${g.note || ""}</p>
    </section>
    ${blocks}
    ${
      g.sources && g.sources.length
        ? `<p class="sources">依据：${g.sources.map(sourceLabel).join("；")}</p>`
        : ""
    }`;
}

function renderPatterns() {
  const P = DATA.patterns;
  const verdict = P.verdictOnFubi
    ? `<div class="card">
        <h3>辅弼与紫微：谁对？</h3>
        <p class="prose"><strong>结论：${P.verdictOnFubi.conclusion}</strong></p>
        <p class="prose">${P.verdictOnFubi.detail}</p>
        <p class="sources">依据：${(P.verdictOnFubi.sources || []).map(sourceLabel).join("；")}</p>
      </div>`
    : "";
  const groups = {};
  for (const pat of P.patterns) {
    (groups[pat.category] || (groups[pat.category] = [])).push(pat);
  }
  const blocks = Object.entries(groups)
    .map(([cat, list]) => {
      const rows = list
        .map(
          (p) => `<tr>
          <th>${p.name}</th>
          <td><span class="tag">${p.category}</span></td>
          <td class="prose">${p.condition}</td>
          <td class="prose">${p.effect}</td>
          <td class="muted">${p.classic || ""}</td>
        </tr>`
        )
        .join("");
      return `<div class="card"><h3>${cat}</h3>
        <table class="table">
          <thead><tr><th>格局</th><th>类</th><th>成格条件</th><th>影响大意</th><th>古诀/出处</th></tr></thead>
          <tbody>${rows}</tbody>
        </table></div>`;
    })
    .join("");
  $("#content").innerHTML = `
    <section class="hero">
      <h2>特殊成格</h2>
      <p>${P.note}</p>
    </section>
    ${verdict}
    ${blocks}`;
}

function renderSanfang() {
  const s = DATA.palaces.sanfangSizheng;
  $("#content").innerHTML = `
    <div class="card">
      <h3>三方四正</h3>
      <p class="prose">${s.definition}</p>
      <div class="section-title">命盘四正</div>
      <p class="prose">${s.lifeKey.命宫.join("、")}。${s.lifeKey.note}</p>
      <div class="section-title">地支三合</div>
      <ul class="list">
        ${Object.entries(s.branchTriads).map(([k, v]) => `<li>${k} · ${v}</li>`).join("")}
      </ul>
      <p class="sources">依据：${s.sources.map(sourceLabel).join("；")}</p>
    </div>`;
}

function renderBrightness(b) {
  if (!b) return "";
  if (b.庙旺说明 || b.说明) {
    return `<p class="prose">${b.庙旺说明 || b.说明}${b.注 ? "（" + b.注 + "）" : ""}</p>`;
  }
  const rows = Object.entries(b)
    .filter(([k]) => !["注", "说明", "庙旺说明"].includes(k))
    .map(([k, v]) => `<tr><th>${k}</th><td>${Array.isArray(v) ? v.join("、") || "—" : v}</td></tr>`)
    .join("");
  return `<table class="table"><tbody>${rows}</tbody></table>`;
}

function renderPalaceConditions(list) {
  if (!list || !list.length) return "";
  return list
    .map((c) => {
      const aspects = (c.aspects || [])
        .map((a) => `<span class="tag celadon">${a}</span>`)
        .join("");
      return `<div class="other-effects">
        <span class="condition">条件：${c.condition || ""}</span>
        ${aspects ? `<div class="meta-row" style="margin:0.35rem 0">${aspects}</div>` : ""}
        <div class="prose">${c.effect || ""}</div>
      </div>`;
    })
    .join("");
}

function renderAspectTags(aspects) {
  if (!aspects || !aspects.length) return "";
  return `<div class="meta-row" style="margin:0.35rem 0">${aspects
    .map((a) => `<span class="tag celadon">${a}</span>`)
    .join("")}</div>`;
}

function renderAspectEffect(item) {
  if (!item) return "";
  if (typeof item === "string") return `<div class="prose">${item}</div>`;
  return `${renderAspectTags(item.aspects)}<div class="prose">${item.effect || ""}</div>`;
}

function renderPalaceBrightness(levels) {
  if (!levels || typeof levels !== "object") return "";
  const order = ["庙旺", "平常", "落陷"];
  const blocks = order
    .filter((k) => levels[k])
    .map((k) => {
      const item = levels[k];
      return `<div class="other-effects"><span class="condition">${k}</span>${renderAspectEffect(item)}</div>`;
    })
    .join("");
  if (!blocks) return "";
  return `<div class="section-title" style="margin-top:0.75rem">庙 · 平 · 陷（无条件时）</div>${blocks}`;
}

function renderPalaceSihua(sihua) {
  if (!sihua || typeof sihua !== "object") return "";
  const lines = ["化禄", "化权", "化科", "化忌"]
    .filter((k) => sihua[k])
    .map((k) => {
      const item = sihua[k];
      if (typeof item === "string") return `<li><strong>${k}：</strong>${item}</li>`;
      const tags = (item.aspects || []).map((a) => `<span class="tag celadon">${a}</span>`).join(" ");
      return `<li><strong>${k}</strong> ${tags}<div class="prose">${item.effect || ""}</div></li>`;
    })
    .join("");
  if (!lines) return "";
  return `<div class="section-title" style="margin-top:0.75rem">本宫四化</div><ul class="list">${lines}</ul>`;
}

function palaceAnchorId(palace) {
  return "palace-" + String(palace || "").replace(/\s+/g, "");
}

function renderPalaceEffects(effects) {
  if (!effects || !effects.length) return "<p class='muted'>暂无分宫细断。</p>";
  return `<div class="palace-grid" id="star-palaces">${effects
    .map((e) => {
      const legacy = (e.affectsOther || []).map((o) => ({
        condition: o.condition || e.condition,
        aspects: o.aspects || [],
        effect: o.effect,
      }));
      const conditions = e.conditions && e.conditions.length ? e.conditions : legacy;
      const aid = palaceAnchorId(e.palace);
      return `<article class="palace-item" id="${aid}">
        <h4>${e.palace}</h4>
        <div class="prose">${e.effect || ""}</div>
        ${renderPalaceBrightness(e.brightnessByLevel)}
        ${renderPalaceConditions(conditions)}
        ${renderPalaceSihua(e.sihua)}
      </article>`;
    })
    .join("")}</div>`;
}

function relatedPatternsOf(star) {
  const ids = star.relatedPatterns || [];
  if (!ids.length || !DATA.patterns) return [];
  return DATA.patterns.patterns.filter((p) => ids.includes(p.id));
}

function renderRelatedPatterns(star) {
  const pats = relatedPatternsOf(star);
  if (!pats.length) return "";
  const items = pats
    .map(
      (p) => `<div class="palace-item" id="pattern-${p.id}">
        <h4>${p.name} <span class="tag">${p.category}</span></h4>
        <span class="condition">条件：${p.condition}</span>
        <div class="prose">${p.effect}</div>
        <p class="muted">${p.classic || ""}</p>
      </div>`
    )
    .join("");
  return `<div class="section-title" id="star-patterns">相关特殊成格 / 联动</div>
    <p class="muted">总表见「特殊成格」。下方各宫条件为按语义逐条撰写；命盘正格多论命宫，宫位组合另有标明。</p>
    <div class="palace-grid">${items}</div>`;
}

function renderStarToc(star) {
  const palaces = (star.palaceEffects || []).map((e) => e.palace).filter(Boolean);
  const pats = relatedPatternsOf(star);
  if (!palaces.length && !pats.length) return "";
  const palaceBtns = palaces
    .map(
      (p) =>
        `<button type="button" class="star-toc-link" data-scroll-to="${palaceAnchorId(p)}">${p.replace(/宫$/, "")}</button>`
    )
    .join("");
  const patBtns = pats
    .map(
      (p) =>
        `<button type="button" class="star-toc-link pattern" data-scroll-to="pattern-${p.id}">${p.name}</button>`
    )
    .join("");
  const collapsed = storageGet("zw-star-toc-collapsed") === "1";
  return `<aside class="star-toc${collapsed ? " collapsed" : ""}" id="starToc" aria-label="本页快捷">
      <div class="star-toc-bar">
        <span class="star-toc-title">本页</span>
        <div class="star-toc-actions">
          <button type="button" class="star-toc-icon" id="starTocTop" title="回到页顶" aria-label="回到页顶">↑</button>
          <button type="button" class="star-toc-icon star-toc-toggle" id="starTocToggle" title="${collapsed ? "展开" : "折叠"}" aria-label="${collapsed ? "展开" : "折叠"}" aria-expanded="${collapsed ? "false" : "true"}">${collapsed ? "+" : "−"}</button>
        </div>
      </div>
      <div class="star-toc-body">
        ${palaceBtns ? `<div class="star-toc-label">十二宫</div><div class="star-toc-links">${palaceBtns}</div>` : ""}
        ${patBtns ? `<div class="star-toc-label">成格</div><div class="star-toc-links">${patBtns}</div>` : ""}
      </div>
    </aside>`;
}

function clampStarTocPos(toc, left, top) {
  const pad = 8;
  const w = toc.offsetWidth || 160;
  const h = toc.offsetHeight || 80;
  const maxL = Math.max(pad, window.innerWidth - w - pad);
  const maxT = Math.max(pad, window.innerHeight - h - pad);
  return {
    left: Math.min(Math.max(pad, left), maxL),
    top: Math.min(Math.max(pad, top), maxT),
  };
}

function applyStarTocPos(toc, left, top) {
  const p = clampStarTocPos(toc, left, top);
  toc.classList.add("is-dragged");
  toc.style.left = p.left + "px";
  toc.style.top = p.top + "px";
  toc.style.right = "auto";
  toc.style.bottom = "auto";
  return p;
}

function restoreStarTocPos(toc) {
  const raw = storageGet("zw-star-toc-pos");
  if (!raw) return;
  try {
    const pos = JSON.parse(raw);
    if (typeof pos.left !== "number" || typeof pos.top !== "number") return;
    applyStarTocPos(toc, pos.left, pos.top);
  } catch (e) {}
}

function bindStarTocDrag(toc) {
  const bar = toc.querySelector(".star-toc-bar");
  if (!bar) return;
  let drag = null;

  const onMove = (e) => {
    if (!drag) return;
    e.preventDefault();
    applyStarTocPos(toc, e.clientX - drag.ox, e.clientY - drag.oy);
  };

  const onUp = (e) => {
    if (!drag) return;
    try {
      bar.releasePointerCapture(drag.pid);
    } catch (err) {}
    toc.classList.remove("dragging");
    const p = applyStarTocPos(toc, e.clientX - drag.ox, e.clientY - drag.oy);
    storageSet("zw-star-toc-pos", JSON.stringify(p));
    drag = null;
    window.removeEventListener("pointermove", onMove);
    window.removeEventListener("pointerup", onUp);
    window.removeEventListener("pointercancel", onUp);
  };

  bar.addEventListener("pointerdown", (e) => {
    if (e.button != null && e.button !== 0) return;
    if (e.target.closest && e.target.closest(".star-toc-icon")) return;
    const rect = toc.getBoundingClientRect();
    drag = { ox: e.clientX - rect.left, oy: e.clientY - rect.top, pid: e.pointerId };
    toc.classList.add("dragging");
    applyStarTocPos(toc, rect.left, rect.top);
    try {
      bar.setPointerCapture(e.pointerId);
    } catch (err) {}
    window.addEventListener("pointermove", onMove, { passive: false });
    window.addEventListener("pointerup", onUp);
    window.addEventListener("pointercancel", onUp);
    e.preventDefault();
  });
}

function bindStarToc() {
  const toc = $("#starToc");
  if (!toc) return;
  const toggle = $("#starTocToggle");
  if (toggle) {
    toggle.addEventListener("click", () => {
      const on = toc.classList.toggle("collapsed");
      toggle.textContent = on ? "+" : "−";
      toggle.title = on ? "展开" : "折叠";
      toggle.setAttribute("aria-label", on ? "展开" : "折叠");
      toggle.setAttribute("aria-expanded", on ? "false" : "true");
      storageSet("zw-star-toc-collapsed", on ? "1" : "0");
      if (toc.classList.contains("is-dragged")) {
        const left = parseFloat(toc.style.left) || 0;
        const top = parseFloat(toc.style.top) || 0;
        applyStarTocPos(toc, left, top);
      }
    });
  }
  const topBtn = $("#starTocTop");
  if (topBtn) {
    topBtn.addEventListener("click", (e) => {
      if (e && e.preventDefault) e.preventDefault();
      if (e && e.stopPropagation) e.stopPropagation();
      scrollPageTop();
    });
  }
  restoreStarTocPos(toc);
  bindStarTocDrag(toc);
  toc.querySelectorAll("[data-scroll-to]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const id = btn.getAttribute("data-scroll-to");
      const el = id && document.getElementById(id);
      if (!el) return;
      el.scrollIntoView({ behavior: "smooth", block: "start" });
      el.classList.add("toc-flash");
      setTimeout(() => el.classList.remove("toc-flash"), 1200);
    });
  });
}

function renderSihuaBlock(sihua) {
  if (!sihua) return "";
  if (sihua.说明) return `<p class="prose">${sihua.说明}</p>`;
  const lines = ["化禄", "化权", "化科", "化忌"]
    .filter((k) => sihua[k])
    .map((k) => `<li><strong>${k}：</strong>${sihua[k]}</li>`)
    .join("");
  return lines ? `<ul class="list">${lines}</ul>` : `<p class="muted">此星不参与生年四化，或仅作四化本体说明。</p>`;
}

function showStar(id) {
  const st = starById(id);
  if (!st) return showOverview();
  state.starId = id;
  state.view = "star";
  setHash(`star/${id}`);
  setActiveNav();

  const be = st.brightnessEffects || {};
  const chars = (st.characteristics || []).map((c) => `<li>${c}</li>`).join("");
  const content = $("#content");
  if (!content) return;
  content.innerHTML = `
    ${renderStarToc(st)}
    <div class="card star-detail">
      <h3>${st.name}</h3>
      <div class="meta-row">
        <span class="tag seal">${st.group}</span>
        <span class="tag celadon">${st.subgroup || ""}</span>
        <span class="tag">${st.element || ""} · ${st.polarity || ""}</span>
        <span class="tag">${st.role || ""}</span>
      </div>
      <div class="section-title" id="star-nature">性质特征</div>
      <p class="prose">${st.nature}</p>
      <ul class="list">${chars}</ul>

      <div class="section-title" id="star-brightness">庙旺地支表</div>
      ${renderBrightness(st.brightness)}
      <p class="prose muted">总括：庙旺 — ${be["庙旺"] || "—"}；落陷 — ${be["落陷"] || "—"}。各宫无条件时的庙/平/陷面向影响见下方宫格。</p>

      <div class="section-title" id="star-sihua">四化总述</div>
      ${renderSihuaBlock(st.sihua)}
      <p class="muted">古籍与倪师均按「化入何宫论何宫」：财帛化禄≠官禄化禄。分宫细断只看下方「本宫四化」。</p>

      <div class="section-title" id="star-palace-head">十二宫影响</div>
      <p class="muted">顺序：坐守总述 → 庙/平/陷（无条件）→ 特殊条件（面向标签）→ 本宫四化（面向标签）。右上角可跳宫。</p>
      ${renderPalaceEffects(st.palaceEffects)}
      ${renderRelatedPatterns(st)}

      <p class="sources">依据：${(st.sources || []).map(sourceLabel).join("；")}</p>
    </div>`;
  bindStarToc();
  // 手机侧栏关闭后滚到正文顶部，避免以为没跳转
  try {
    content.scrollIntoView({ block: "start" });
    window.scrollTo(0, 0);
  } catch (e) {}
}

function renderCalculation() {
  const calc = DATA.calculation;
  const cols = calc.table?.columns || [];
  const tableHead = cols.map((c) => `<th>${c}</th>`).join("");
  const tableBody = (calc.table?.rows || [])
    .map((r) => `<tr>${cols.map((c) => `<td>${r[c] || ""}</td>`).join("")}</tr>`)
    .join("");

  const pre = calc.prerequisite.steps
    .map(
      (s) => `<div class="calc-group"><h4>${s.name}</h4>
      <p class="muted">输入：${s.inputs.join("、")}</p>
      <p class="prose">${s.method}</p></div>`
    )
    .join("");

  const groups = calc.groups
    .map((g) => {
      const methods = g.method
        .map((m) => `<li><strong>${m.name}：</strong>${m.detail}</li>`)
        .join("");
      return `<div class="card calc-group">
        <h4>${g.id}</h4>
        <p class="muted">含星：${g.stars.join("、")}</p>
        <p class="prose"><strong>核心输入：</strong>${g.coreInputs}</p>
        ${g.note ? `<p class="prose">${g.note}</p>` : ""}
        <ul class="list">${methods}</ul>
        <p class="sources">依据：${(g.sources || []).map(sourceLabel).join("；")}</p>
      </div>`;
    })
    .join("");

  $("#content").innerHTML = `
    <section class="hero">
      <h2>星曜推算</h2>
      <p>分组与核心输入参数已收入 <code>data/calculation.json</code>；细则据《紫微斗数全书》通行安星法整理。</p>
    </section>
    <div class="card">
      <h3>安星分组总表</h3>
      <table class="table">
        <thead><tr>${tableHead}</tr></thead>
        <tbody>${tableBody}</tbody>
      </table>
    </div>
    <div class="card">
      <h3>排盘前置</h3>
      ${pre}
    </div>
    ${groups}`;
}

function renderPalaces() {
  const p = DATA.palaces;
  // classical chart display: 巳午未申 / 辰    酉 / 卯    戌 / 寅丑子亥
  const gridOrder = [
    "巳", "午", "未", "申",
    "辰", null, null, "酉",
    "卯", null, null, "戌",
    "寅", "丑", "子", "亥",
  ];
  const byBranch = Object.fromEntries(p.branches.map((b) => [b.branch, b]));

  const cells = gridOrder
    .map((br) => {
      if (!br) return `<div></div>`;
      const b = byBranch[br];
      return `<div class="chart-cell" title="${b.meridian}">
        <div>
          <div class="branch">${b.branch}</div>
          <div class="dir">${b.direction}</div>
        </div>
        <div class="org">${b.zangfu} · ${b.meridian.replace(/经$/, "")}</div>
      </div>`;
    })
    .join("");

  const meanings = p.palaceMeanings
    .map((m) => `<tr><th>${m.name}</th><td>${m.meaning}<div class="sources">${m.sources.map(sourceLabel).join("；")}</div></td></tr>`)
    .join("");

  const organs = p.branches
    .map(
      (b) => `<tr>
      <th>${b.branch}</th>
      <td>${b.direction}</td>
      <td>${b.zangfu}</td>
      <td>${b.meridian}</td>
      <td>${b.bodyPart}</td>
      <td>${b.liuzhu}</td>
    </tr>`
    )
    .join("");

  $("#content").innerHTML = `
    <section class="hero">
      <h2>十二宫 · 方位脏腑</h2>
      <p>${p.chartNote}</p>
    </section>
    <div class="card">
      <h3>排盘宫格（地支 · 方位 · 脏腑）</h3>
      <p class="muted">口诀：肺寅大卯胃辰宫，脾巳心午小未中，申胱酉肾心包戌，亥焦子胆丑肝通。宫格随窗口宽高自动缩放。</p>
      <div class="chart-panel"><div class="chart-wrap">${cells}</div></div>
    </div>
    <div class="card">
      <h3>地支主管表</h3>
      <table class="table">
        <thead><tr><th>地支</th><th>方位</th><th>脏腑</th><th>经脉</th><th>体位参考</th><th>流注</th></tr></thead>
        <tbody>${organs}</tbody>
      </table>
      <p class="sources">依据：倪海厦《天纪》；子午流注</p>
    </div>
    <div class="card">
      <h3>十二宫宫性</h3>
      <table class="table"><tbody>${meanings}</tbody></table>
    </div>`;
}

function renderSihuaTable() {
  const s = DATA.sihua;
  const meanings = Object.entries(s.meanings)
    .map(
      ([k, v]) => `<div class="palace-item"><h4>${k}</h4><p class="prose">${v.nature}</p><p class="prose">${v.general}</p></div>`
    )
    .join("");
  const rows = s.yearStemTable
    .map(
      (r) => `<tr><th>${r.stem}</th><td>${r.化禄}</td><td>${r.化权}</td><td>${r.化科}</td><td>${r.化忌}</td></tr>`
    )
    .join("");

  $("#content").innerHTML = `
    <section class="hero">
      <h2>四化曜</h2>
      <p>${s.note}</p>
    </section>
    <div class="card">
      <h3>四化性质</h3>
      <div class="palace-grid">${meanings}</div>
    </div>
    <div class="card">
      <h3>生年四化表</h3>
      <table class="table">
        <thead><tr><th>年干</th><th>化禄</th><th>化权</th><th>化科</th><th>化忌</th></tr></thead>
        <tbody>${rows}</tbody>
      </table>
      <p class="sources">依据：${s.sources.map(sourceLabel).join("；")}</p>
    </div>`;
}

/* ========== 按宫快查 ========== */
const PQ_SAVE_KEY = "zw-palace-query-saves";
const PQ_STATE_KEY = "zw-palace-query-state";

const palaceQueryState = {
  palace: "命宫",
  /** @type {{ starId: string, brightness: string, sihua: string }[]} */
  rows: [],
};

function pqPalaceList() {
  return (
    (DATA.palaces && DATA.palaces.palaceNamesLifeOrder) || [
      "命宫",
      "兄弟宫",
      "夫妻宫",
      "子女宫",
      "财帛宫",
      "疾厄宫",
      "迁移宫",
      "交友宫",
      "官禄宫",
      "田宅宫",
      "福德宫",
      "父母宫",
    ]
  );
}

function pqLoadWorkingState() {
  try {
    const raw = persistGet(PQ_STATE_KEY);
    if (!raw) return;
    const o = JSON.parse(raw);
    if (o.palace) palaceQueryState.palace = o.palace;
    if (Array.isArray(o.rows)) palaceQueryState.rows = o.rows;
  } catch (e) {}
}

function pqSaveWorkingState() {
  persistSet(
    PQ_STATE_KEY,
    JSON.stringify({ palace: palaceQueryState.palace, rows: palaceQueryState.rows })
  );
}

function pqLoadSaves() {
  try {
    const raw = persistGet(PQ_SAVE_KEY);
    const o = raw ? JSON.parse(raw) : { records: [] };
    return Array.isArray(o.records) ? o.records : [];
  } catch (e) {
    return [];
  }
}

function pqWriteSaves(records) {
  persistSet(PQ_SAVE_KEY, JSON.stringify({ records }));
}

function pqStarHeadName(rows) {
  const chars = [];
  for (const r of rows) {
    const st = starById(r.starId);
    if (st && st.name) chars.push(st.name.charAt(0));
  }
  const full = chars.join("") || "空盘";
  if (full.length <= 8) return full;
  return full.slice(0, 8) + "…";
}

/** 存档显示名：用户名或星首字.宫.几星 */
function pqSaveName(rows, palace, custom) {
  const head = String(custom || "").trim() || pqStarHeadName(rows);
  const gong = pqPalaceLabel(palace || palaceQueryState.palace || "命宫");
  const n = (rows || []).filter((r) => r.starId).length;
  return `${head}.${gong}.${n}星`;
}

function pqInitialById() {
  return (DATA.starInitials && DATA.starInitials.byId) || {};
}

function pqStarsByInitialCode() {
  const map = {};
  const byId = pqInitialById();
  for (const st of DATA.stars.stars) {
    const code = byId[st.id];
    if (!code) continue;
    (map[code] || (map[code] = [])).push(st);
  }
  return map;
}

/** 将 zwtf 等拆成星码序列；歧义项 candidates 多于 1 */
function pqParseInitialInput(raw) {
  const input = String(raw || "")
    .toLowerCase()
    .replace(/[^a-z]/g, "");
  if (!input) return { ok: false, error: "请输入拼音首字母，如 zwtf", parts: [] };
  const byCode = pqStarsByInitialCode();
  const lengths = [...new Set(Object.keys(byCode).map((k) => k.length))].sort((a, b) => b - a);
  const maxLen = lengths[0] || 2;
  const parts = [];
  const skippedLetters = [];
  let i = 0;
  while (i < input.length) {
    let hit = null;
    for (let len = maxLen; len >= 1; len--) {
      if (i + len > input.length) continue;
      const sub = input.slice(i, i + len);
      const cands = byCode[sub];
      if (cands && cands.length) {
        hit = { code: sub, candidates: cands };
        break;
      }
    }
    if (!hit) {
      // 查不到的字母自动跳过，继续解析后面
      skippedLetters.push(input[i]);
      i += 1;
      continue;
    }
    parts.push(hit);
    i += hit.code.length;
  }
  if (!parts.length) {
    return {
      ok: false,
      error: skippedLetters.length
        ? `没有识别到星曜（已跳过：${skippedLetters.join("")}）`
        : "请输入拼音首字母，如 zwtf",
      parts: [],
      skippedLetters,
    };
  }
  return { ok: true, parts, error: "", skippedLetters };
}

function pqExistingStarIds() {
  return new Set(palaceQueryState.rows.map((r) => r.starId).filter(Boolean));
}

/** 杂曜/禄马默认「平常」，其余默认未选 */
function pqDefaultBrightness(starId) {
  const st = starById(starId);
  return st && (st.group === "杂曜" || st.group === "禄马") ? "平常" : "";
}

function pqAddStarId(starId) {
  if (!starId) return false;
  if (pqExistingStarIds().has(starId)) return false;
  palaceQueryState.rows.push({
    starId,
    brightness: pqDefaultBrightness(starId),
    sihua: "无",
  });
  return true;
}

function pqPickStarModal(code, candidates) {
  return new Promise((resolve) => {
    const old = $("#pqModal");
    if (old) old.remove();
    const mask = document.createElement("div");
    mask.id = "pqModal";
    mask.className = "pq-modal-mask";
    const btns = candidates
      .map(
        (c) =>
          `<button type="button" class="pq-modal-opt" data-id="${c.id}">${c.name}<span class="muted">${c.group || ""}</span></button>`
      )
      .join("");
    mask.innerHTML = `<div class="pq-modal" role="dialog" aria-modal="true">
      <div class="pq-modal-title">首字母「${code}」有多颗星，请选择</div>
      <div class="pq-modal-list">${btns}</div>
      <button type="button" class="pq-btn pq-modal-cancel">取消</button>
    </div>`;
    document.body.appendChild(mask);
    const done = (val) => {
      mask.remove();
      resolve(val);
    };
    mask.querySelector(".pq-modal-cancel").addEventListener("click", () => done(null));
    mask.addEventListener("click", (e) => {
      if (e.target === mask) done(null);
    });
    mask.querySelectorAll(".pq-modal-opt").forEach((btn) => {
      btn.addEventListener("click", () => {
        const st = candidates.find((c) => c.id === btn.getAttribute("data-id"));
        done(st || null);
      });
    });
  });
}

function pqEscapeRe(s) {
  return String(s).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

/** 自定义名 + 同宫已有存档时：覆盖或新增(1)(2) */
function pqSaveConflictModal(custom, palace, existingName) {
  return new Promise((resolve) => {
    const old = $("#pqModal");
    if (old) old.remove();
    const mask = document.createElement("div");
    mask.id = "pqModal";
    mask.className = "pq-modal-mask";
    const gong = pqPalaceLabel(palace);
    mask.innerHTML = `<div class="pq-modal" role="dialog" aria-modal="true">
      <div class="pq-modal-title">「${custom}」在${gong}宫已有存档</div>
      <p class="muted" style="margin:0.35rem 0 0.65rem">现有：${existingName}</p>
      <div class="pq-modal-list">
        <button type="button" class="pq-modal-opt" data-act="overwrite">覆盖原存档</button>
        <button type="button" class="pq-modal-opt" data-act="new">新增为 (1)(2)…</button>
      </div>
      <button type="button" class="pq-btn pq-modal-cancel">取消</button>
    </div>`;
    document.body.appendChild(mask);
    const done = (val) => {
      mask.remove();
      resolve(val);
    };
    mask.querySelector(".pq-modal-cancel").addEventListener("click", () => done(null));
    mask.addEventListener("click", (e) => {
      if (e.target === mask) done(null);
    });
    mask.querySelectorAll("[data-act]").forEach((btn) => {
      btn.addEventListener("click", () => done(btn.getAttribute("data-act")));
    });
  });
}

function pqNextNumberedName(rows, palace, custom, records) {
  const gong = pqPalaceLabel(palace);
  const nStars = (rows || []).filter((r) => r.starId).length;
  const re = new RegExp(
    `^${pqEscapeRe(custom)}(?:\\((\\d+)\\))?\\.${pqEscapeRe(gong)}\\.(\\d+)星$`
  );
  let max = 0;
  for (const r of records) {
    if (r.palace !== palace || (r.customName || "") !== custom) continue;
    const m = String(r.name || "").match(re);
    if (!m) continue;
    const num = m[1] ? parseInt(m[1], 10) : 0;
    if (num > max) max = num;
  }
  return `${custom}(${max + 1}).${gong}.${nStars}星`;
}

async function pqQuickAddFromInput() {
  const input = $("#pqQuick");
  const raw = input ? input.value.trim() : "";
  const parsed = pqParseInitialInput(raw);
  if (!parsed.ok) {
    alert(parsed.error);
    return;
  }
  const added = [];
  const skipped = [];
  for (const part of parsed.parts) {
    const exist = pqExistingStarIds();
    const available = part.candidates.filter((c) => !exist.has(c.id) && !added.includes(c.id));
    if (!available.length) {
      skipped.push(...part.candidates.map((c) => c.name));
      continue;
    }
    let st = null;
    if (available.length === 1) {
      st = available[0];
    } else {
      st = await pqPickStarModal(part.code, available);
      if (!st) return; // 用户取消
    }
    if (pqExistingStarIds().has(st.id) || added.includes(st.id)) {
      skipped.push(st.name);
      continue;
    }
    pqAddStarId(st.id);
    added.push(st.id);
  }
  pqSaveWorkingState();
  if (input) input.value = "";
  showPalaceQuery();
  const tips = [];
  if (parsed.skippedLetters && parsed.skippedLetters.length) {
    tips.push(`已跳过无法识别字母：${parsed.skippedLetters.join("")}`);
  }
  if (!added.length && skipped.length) {
    tips.push(`均已在列表中：${[...new Set(skipped)].join("、")}`);
  } else if (skipped.length) {
    tips.push(`已存在未再加：${[...new Set(skipped)].join("、")}`);
  }
  if (tips.length) alert(tips.join("\n"));
}

function pqStarOptionsHtml(selectedId) {
  const stars = (DATA.stars && DATA.stars.stars) || [];
  return (
    `<option value="">选星…</option>` +
    stars.map((s) => `<option value="${s.id}"${s.id === selectedId ? " selected" : ""}>${s.name}</option>`).join("")
  );
}

function pqPalaceLabel(p) {
  return String(p || "").replace(/宫$/, "");
}

function pqSihuaKey(uiVal) {
  if (!uiVal || uiVal === "无") return "";
  const map = { 禄: "化禄", 权: "化权", 科: "化科", 忌: "化忌", 化禄: "化禄", 化权: "化权", 化科: "化科", 化忌: "化忌" };
  return map[uiVal] || "";
}

function pqSihuaUi(stored) {
  if (!stored || stored === "无") return "无";
  return String(stored).replace(/^化/, "") || "无";
}

function pqFindPalaceEffect(star, palace) {
  if (!star || !star.palaceEffects) return null;
  return star.palaceEffects.find((e) => e.palace === palace) || null;
}

function pqRenderStarBlocks(star, palace, brightness, sihuaUi) {
  const pe = pqFindPalaceEffect(star, palace);
  if (!pe) {
    return `<div class="pq-miss muted">「${star.name}」在「${pqPalaceLabel(palace)}」暂无分宫细断。</div>`;
  }
  const sihua = pqSihuaKey(sihuaUi);
  const filterOn = Boolean(brightness) || Boolean(sihua);
  const parts = [];
  if (!filterOn) {
    parts.push(`<div class="prose">${pe.effect || ""}</div>`);
    parts.push(renderPalaceBrightness(pe.brightnessByLevel));
    parts.push(renderPalaceConditions(pe.conditions));
    parts.push(renderPalaceSihua(pe.sihua));
  } else {
    if (brightness) {
      const item = pe.brightnessByLevel && pe.brightnessByLevel[brightness];
      if (item) {
        parts.push(
          `<div class="other-effects"><span class="condition">${brightness}</span>${renderAspectEffect(item)}</div>`
        );
      } else {
        parts.push(`<p class="muted">无「${brightness}」档批语。</p>`);
      }
    }
    if (sihua) {
      const item = pe.sihua && pe.sihua[sihua];
      if (item) {
        if (typeof item === "string") {
          parts.push(`<div class="other-effects"><span class="condition">${sihua}</span><div class="prose">${item}</div></div>`);
        } else {
          parts.push(
            `<div class="other-effects"><span class="condition">${sihua}</span>${renderAspectEffect(item)}</div>`
          );
        }
      } else {
        parts.push(`<p class="muted">本宫无「${sihua}」批语。</p>`);
      }
    }
  }
  return parts.filter(Boolean).join("");
}

function pqRenderResults() {
  const palace = palaceQueryState.palace;
  const filled = palaceQueryState.rows.filter((r) => r.starId);
  if (!filled.length) {
    return `<div class="card empty">请添加本宫星曜。未选亮度/四化时显示该星该宫全部通用批语；点选后仅显示对应档。</div>`;
  }
  return filled
    .map((row, idx) => {
      const st = starById(row.starId);
      if (!st) {
        return `<div class="card"><h3>第 ${idx + 1} 颗</h3><p class="muted">星曜无效</p></div>`;
      }
      const sihuaUi = pqSihuaUi(row.sihua);
      const filterHint =
        row.brightness || pqSihuaKey(sihuaUi)
          ? `<span class="tag">${[row.brightness, pqSihuaKey(sihuaUi)].filter(Boolean).join(" · ")}</span>`
          : `<span class="tag celadon">通用</span>`;
      return `<div class="card pq-result">
        <h3>${st.name} ${filterHint}</h3>
        ${pqRenderStarBlocks(st, palace, row.brightness || "", sihuaUi)}
      </div>`;
    })
    .join("");
}

function pqRenderSaveList() {
  const records = pqLoadSaves();
  if (!records.length) return `<p class="muted">暂无存档。</p>`;
  return `<ul class="pq-saves">${records
    .map(
      (r) => `<li>
      <button type="button" class="linkish pq-load" data-id="${r.id}">${r.name}</button>
      <button type="button" class="pq-del" data-id="${r.id}" title="删除">删</button>
    </li>`
    )
    .join("")}</ul>
    <button type="button" class="pq-btn" id="pqClearSaves">清空存档</button>`;
}

function showPalaceQuery() {
  state.view = "palace-query";
  state.starId = null;
  setHash("palace-query");
  setActiveNav();
  pqLoadWorkingState();
  if (!palaceQueryState.palace) palaceQueryState.palace = "命宫";

  const palaces = pqPalaceList();
  const palaceOpts = palaces
    .map(
      (p) =>
        `<option value="${p}"${p === palaceQueryState.palace ? " selected" : ""}>${pqPalaceLabel(p)}</option>`
    )
    .join("");

  const rowsHtml = palaceQueryState.rows
    .map((row, i) => {
      const sihuaUi = pqSihuaUi(row.sihua);
      return `<div class="pq-row" data-i="${i}">
        <select class="pq-star" aria-label="星">${pqStarOptionsHtml(row.starId)}</select>
        <select class="pq-bright" aria-label="亮度">
          <option value=""${!row.brightness ? " selected" : ""}>未选</option>
          <option value="庙旺"${row.brightness === "庙旺" ? " selected" : ""}>庙旺</option>
          <option value="平常"${row.brightness === "平常" ? " selected" : ""}>平常</option>
          <option value="落陷"${row.brightness === "落陷" ? " selected" : ""}>落陷</option>
        </select>
        <select class="pq-sihua" aria-label="四化">
          <option value="无"${sihuaUi === "无" ? " selected" : ""}>无</option>
          <option value="禄"${sihuaUi === "禄" ? " selected" : ""}>禄</option>
          <option value="权"${sihuaUi === "权" ? " selected" : ""}>权</option>
          <option value="科"${sihuaUi === "科" ? " selected" : ""}>科</option>
          <option value="忌"${sihuaUi === "忌" ? " selected" : ""}>忌</option>
        </select>
        <button type="button" class="pq-btn pq-remove" title="删除">删</button>
      </div>`;
    })
    .join("");

  $("#content").innerHTML = `
    <section class="hero">
      <h2>按宫快查</h2>
      <p>选宫并添加星；亮度「未选」时三档都显示，杂曜默认「平常」，四化默认「无」。换宫保留设定。</p>
    </section>
    <div class="card pq-panel">
      <div class="pq-toolbars">
        <div class="pq-toolbar">
          <label>宫
            <select id="pqPalace">${palaceOpts}</select>
          </label>
          <button type="button" class="pq-btn" id="pqAdd">添加</button>
          <button type="button" class="pq-btn" id="pqClear">清空</button>
        </div>
        <div class="pq-toolbar">
          <label class="pq-quick-label">速加
            <input id="pqQuick" class="pq-quick" type="text" placeholder="zwtf" autocomplete="off" spellcheck="false" />
          </label>
          <button type="button" class="pq-btn" id="pqQuickAdd">加入</button>
          <label class="pq-quick-label">名称
            <input id="pqSaveTitle" class="pq-quick pq-save-title" type="text" placeholder="可空=星首字" autocomplete="off" />
          </label>
          <button type="button" class="pq-btn" id="pqSave">存储</button>
        </div>
      </div>
      <div class="pq-rows" id="pqRows">${rowsHtml || `<p class="muted">尚未添加。</p>`}</div>
      <div class="pq-save-box">
        <h3>存档</h3>
        <div id="pqSaveList">${pqRenderSaveList()}</div>
      </div>
    </div>
    <div class="section-title">本宫影响汇总</div>
    <div id="pqResults">${pqRenderResults()}</div>`;

  bindPalaceQuery();
}

function bindPalaceQuery() {
  const syncFromDom = () => {
    const rows = [];
    $("#content").querySelectorAll(".pq-row").forEach((el) => {
      rows.push({
        starId: el.querySelector(".pq-star").value,
        brightness: el.querySelector(".pq-bright").value,
        sihua: el.querySelector(".pq-sihua").value,
      });
    });
    palaceQueryState.rows = rows;
    palaceQueryState.palace = $("#pqPalace").value;
    pqSaveWorkingState();
  };

  const refreshResultsOnly = () => {
    syncFromDom();
    const box = $("#pqResults");
    if (box) box.innerHTML = pqRenderResults();
    const list = $("#pqSaveList");
    if (list) list.innerHTML = pqRenderSaveList();
    bindPalaceQuerySaves();
  };

  $("#pqPalace").addEventListener("change", () => {
    palaceQueryState.palace = $("#pqPalace").value;
    pqSaveWorkingState();
    refreshResultsOnly();
  });

  $("#pqAdd").addEventListener("click", () => {
    syncFromDom();
    palaceQueryState.rows.push({ starId: "", brightness: "", sihua: "无" });
    pqSaveWorkingState();
    showPalaceQuery();
  });

  const quickAdd = () => {
    syncFromDom();
    pqQuickAddFromInput();
  };
  const quickBtn = $("#pqQuickAdd");
  if (quickBtn) quickBtn.addEventListener("click", quickAdd);
  const quickInput = $("#pqQuick");
  if (quickInput) {
    quickInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        quickAdd();
      }
    });
  }

  $("#pqClear").addEventListener("click", () => {
    palaceQueryState.rows = [];
    pqSaveWorkingState();
    showPalaceQuery();
  });

  $("#pqSave").addEventListener("click", async () => {
    syncFromDom();
    const valid = palaceQueryState.rows.filter((r) => r.starId);
    if (!valid.length) {
      alert("请先添加至少一颗星曜再存储。");
      return;
    }
    const titleEl = $("#pqSaveTitle");
    const custom = titleEl ? titleEl.value.trim() : "";
    const palace = palaceQueryState.palace;
    const records = pqLoadSaves();
    let displayName = pqSaveName(valid, palace, custom);
    let overwriteId = null;

    // 仅自定义名称时：同名同宫弹出覆盖 / 新增(1)(2)
    if (custom) {
      const dups = records.filter(
        (r) => r.palace === palace && (r.customName || "") === custom
      );
      if (dups.length) {
        const act = await pqSaveConflictModal(custom, palace, dups[0].name);
        if (!act) return;
        if (act === "overwrite") {
          overwriteId = dups[0].id;
          displayName = dups[0].name || displayName;
        } else {
          displayName = pqNextNumberedName(valid, palace, custom, records);
        }
      }
    }

    const payload = {
      name: displayName,
      customName: custom,
      palace,
      stars: valid.map((r) => ({ ...r })),
      savedAt: Date.now(),
    };
    if (overwriteId) {
      const idx = records.findIndex((r) => r.id === overwriteId);
      if (idx >= 0) records[idx] = { ...records[idx], ...payload };
      else records.unshift({ id: overwriteId, ...payload });
    } else {
      records.unshift({
        id: String(Date.now()) + "-" + Math.random().toString(16).slice(2, 6),
        ...payload,
      });
    }
    while (records.length > 100) records.pop();
    pqWriteSaves(records);
    if (titleEl) titleEl.value = "";
    alert(overwriteId ? `已覆盖「${displayName}」` : `已存储「${displayName}」`);
    const list = $("#pqSaveList");
    if (list) list.innerHTML = pqRenderSaveList();
    bindPalaceQuerySaves();
  });

  $("#content").querySelectorAll(".pq-row").forEach((el) => {
    el.querySelector(".pq-star").addEventListener("change", (e) => {
      const bright = el.querySelector(".pq-bright");
      if (bright) bright.value = pqDefaultBrightness(e.target.value);
      refreshResultsOnly();
    });
    el.querySelector(".pq-bright").addEventListener("change", refreshResultsOnly);
    el.querySelector(".pq-sihua").addEventListener("change", refreshResultsOnly);
    el.querySelector(".pq-remove").addEventListener("click", () => {
      const i = Number(el.getAttribute("data-i"));
      syncFromDom();
      palaceQueryState.rows.splice(i, 1);
      pqSaveWorkingState();
      showPalaceQuery();
    });
  });

  bindPalaceQuerySaves();
}

function bindPalaceQuerySaves() {
  const clearBtn = $("#pqClearSaves");
  if (clearBtn) {
    clearBtn.onclick = () => {
      if (!confirm("确定清空全部存档？")) return;
      pqWriteSaves([]);
      const list = $("#pqSaveList");
      if (list) list.innerHTML = pqRenderSaveList();
      bindPalaceQuerySaves();
    };
  }
  $("#content").querySelectorAll(".pq-load").forEach((btn) => {
    btn.onclick = () => {
      const id = btn.getAttribute("data-id");
      const rec = pqLoadSaves().find((r) => r.id === id);
      if (!rec) return;
      palaceQueryState.palace = rec.palace || "命宫";
      palaceQueryState.rows = (rec.stars || []).map((s) => ({
        starId: s.starId,
        brightness: s.brightness || "",
        sihua: pqSihuaUi(s.sihua || "无"),
      }));
      pqSaveWorkingState();
      showPalaceQuery();
    };
  });
  $("#content").querySelectorAll(".pq-del").forEach((btn) => {
    btn.onclick = () => {
      const id = btn.getAttribute("data-id");
      pqWriteSaves(pqLoadSaves().filter((r) => r.id !== id));
      const list = $("#pqSaveList");
      if (list) list.innerHTML = pqRenderSaveList();
      bindPalaceQuerySaves();
    };
  });
}

function closeMobileNav() {
  $("#sidebar").classList.remove("open");
}

boot();
