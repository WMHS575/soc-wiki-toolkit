const state = {
  backend: "auto",
  home: null,
  selectedGame: null,
  selectedPage: null,
  gameDetail: null,
  pageDetail: null,
  navExpanded: {},
  searchPayload: null,
  searchReturnTo: "/wiki",
  searchScopeGame: null,
};

const el = {
  searchInput: document.getElementById("searchInput"),
  searchButton: document.getElementById("searchButton"),
  searchScopeHint: document.getElementById("searchScopeHint"),
  searchView: document.getElementById("searchView"),
  searchPageTitle: document.getElementById("searchPageTitle"),
  searchBackButton: document.getElementById("searchBackButton"),
  searchUpLink: document.getElementById("searchUpLink"),
  searchContext: document.getElementById("searchContext"),
  searchResults: document.getElementById("searchResults"),
  homeView: document.getElementById("homeView"),
  detailView: document.getElementById("detailView"),
  gamesMeta: document.getElementById("gamesMeta"),
  gameCards: document.getElementById("gameCards"),
  featuredShowcase: document.getElementById("featuredShowcase"),
  recentUpdates: document.getElementById("recentUpdates"),
  latestReport: document.getElementById("latestReport"),
  upcomingList: document.getElementById("upcomingList"),
  detailBreadcrumbLabel: document.getElementById("detailBreadcrumbLabel"),
  detailTitle: document.getElementById("detailTitle"),
  detailLead: document.getElementById("detailLead"),
  detailChips: document.getElementById("detailChips"),
  detailDirectory: document.getElementById("detailDirectory"),
  pageTitle: document.getElementById("pageTitle"),
  pageBadges: document.getElementById("pageBadges"),
  pageMeta: document.getElementById("pageMeta"),
  pageContent: document.getElementById("pageContent"),
  detailPageLayout: document.querySelector(".detail-page-layout"),
};

const SITE_TITLE = "SOC研究组竞品WIKI";
const HOME_SHOWCASE_SLUG = "";
const HOME_SHOWCASE_CONFIG = {};
const HOME_GAME_GROUPS = [{key: "other", title: "本地研究竞品", slugs: []}];

async function fetchJson(path) {
  const response = await fetch(path, { cache: "no-store", credentials: "same-origin" });
  if (!response.ok) throw new Error(`${response.status} ${response.statusText}`);
  return response.json();
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function empty(message) {
  return `<div class="empty">${escapeHtml(message)}</div>`;
}

function badge(text, kind = "") {
  return `<span class="badge ${kind}">${escapeHtml(text)}</span>`;
}

function formatTime(value) {
  if (!value) return "未记录";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return date.toLocaleString("zh-CN", { hour12: false });
}

function routeFromLocation() {
  const url = new URL(window.location.href);
  if (url.pathname === "/wiki/search") {
    return {
      view: "search",
      slug: url.searchParams.get("game_slug"),
      page: null,
      query: url.searchParams.get("q") || "",
      returnTo: url.searchParams.get("return_to") || "/wiki",
    };
  }

  const match = url.pathname.match(/^\/wiki\/game\/([^/]+)$/);
  if (match) {
    return {
      view: "game",
      slug: decodeURIComponent(match[1]),
      page: url.searchParams.get("page"),
      query: "",
      returnTo: "",
    };
  }

  return {
    view: "home",
    slug: null,
    page: null,
    query: "",
    returnTo: "",
  };
}

function gameRoute(slug, page = null) {
  const url = new URL(window.location.origin + `/wiki/game/${encodeURIComponent(slug)}`);
  if (page) url.searchParams.set("page", page);
  return `${url.pathname}${url.search}`;
}

function searchRoute(query, gameSlug = "", returnTo = "/wiki") {
  const url = new URL(window.location.origin + "/wiki/search");
  url.searchParams.set("q", query);
  if (gameSlug) url.searchParams.set("game_slug", gameSlug);
  if (returnTo) url.searchParams.set("return_to", returnTo);
  return `${url.pathname}${url.search}`;
}

function navigate(path) {
  if (`${window.location.pathname}${window.location.search}` !== path) {
    window.history.pushState({}, "", path);
  }
  applyRoute().catch((error) => {
    el.gameCards.innerHTML = empty(`页面切换失败：${error.message}`);
  });
}

function gameName(game) {
  return game?.name_zh || game?.name_en || game?.slug || "未命名游戏";
}

function gameLabel(slug) {
  const current = state.gameDetail?.game;
  const game = current?.slug === slug ? current : (state.home?.games || []).find((item) => item.slug === slug);
  return game ? gameName(game) : slug;
}

function groupHomeGames(games) {
  const groups = HOME_GAME_GROUPS.map((group) => ({
    ...group,
    items: [],
  }));
  const groupByKey = new Map(groups.map((group) => [group.key, group]));
  const slugToGroup = new Map();

  HOME_GAME_GROUPS.forEach((group) => {
    group.slugs.forEach((slug) => {
      slugToGroup.set(slug, group.key);
    });
  });

  games.forEach((game) => {
    const targetKey = slugToGroup.get(game.slug) || "other";
    groupByKey.get(targetKey)?.items.push(game);
  });

  groups.forEach((group) => {
    const order = new Map(group.slugs.map((slug, index) => [slug, index]));
    group.items.sort((left, right) => {
      const leftRank = order.has(left.slug) ? order.get(left.slug) : Number.MAX_SAFE_INTEGER;
      const rightRank = order.has(right.slug) ? order.get(right.slug) : Number.MAX_SAFE_INTEGER;
      if (leftRank !== rightRank) return leftRank - rightRank;
      return gameName(left).localeCompare(gameName(right), "zh-CN");
    });
  });

  return groups.filter((group) => group.items.length);
}

function normalizeResultPageSlug(gameSlug, slug) {
  if (!slug) return null;
  const normalized = String(slug);
  const prefix = `${gameSlug}/`;
  return normalized.startsWith(prefix) ? normalized.slice(prefix.length) : normalized;
}

function resultReaderRoute(item) {
  if (item?.reader_url) return item.reader_url;
  if (!item?.game_slug || !item?.slug) return null;
  const pageSlug = normalizeResultPageSlug(item.game_slug, item.slug);
  return pageSlug ? gameRoute(item.game_slug, pageSlug) : null;
}

function currentReturnRoute() {
  const route = routeFromLocation();
  if (route.view === "search") {
    return route.returnTo || (route.slug ? gameRoute(route.slug) : "/wiki");
  }
  return `${window.location.pathname}${window.location.search}` || "/wiki";
}

function directoryNodeContainsPage(node, targetSlug) {
  if (!node || !targetSlug) return false;
  if (node.slug === targetSlug) return true;
  return (node.items || []).some((item) => directoryNodeContainsPage(item, targetSlug));
}

function isDirectoryGroupExpanded(node) {
  if (!node?.node_key) return true;
  if (Object.prototype.hasOwnProperty.call(state.navExpanded, node.node_key)) {
    return state.navExpanded[node.node_key];
  }
  return Boolean(node.default_expanded) || directoryNodeContainsPage(node, state.pageDetail?.directory_slug || state.selectedPage);
}

function renderDirectoryNodes(nodes, gameSlug, depth = 0) {
  return (nodes || [])
    .map((item, index) => {
      const depthStyle = `--nav-depth:${depth};`;
      if ((item.items || []).length) {
        const expanded = isDirectoryGroupExpanded(item);
        const nodeKey = item.node_key || `${gameSlug}|${depth}|${index}|${item.label || "group"}`;
        return `
          <div class="wiki-nav-branch">
            <button
              type="button"
              class="wiki-nav-toggle ${expanded ? "expanded" : ""}"
              data-nav-toggle="${escapeHtml(nodeKey)}"
              aria-expanded="${expanded ? "true" : "false"}"
              style="${depthStyle}"
            >
              <span class="wiki-nav-toggle-label">${escapeHtml(item.label || "未命名层级")}</span>
              <span class="wiki-nav-caret" aria-hidden="true">⌄</span>
            </button>
            <div class="wiki-nav-children" ${expanded ? "" : "hidden"}>
              ${renderDirectoryNodes(item.items || [], gameSlug, depth + 1)}
            </div>
          </div>
        `;
      }

      return `
        <a
          class="wiki-nav-link ${(state.pageDetail?.directory_slug || state.selectedPage) === item.slug ? "active" : ""}"
          href="${escapeHtml(item.reader_url || gameRoute(gameSlug, item.slug))}"
          data-route-game="${escapeHtml(gameSlug)}"
          data-route-game-page="${escapeHtml(item.slug)}"
          style="${depthStyle}"
        >
          <span>${escapeHtml(item.label)}</span>
        </a>
      `;
    })
    .join("");
}

function syncDetailScrollHeight() {
  const layout = el.detailPageLayout;
  if (!layout || el.detailView.hidden || window.innerWidth <= 1200) {
    document.documentElement.style.removeProperty("--detail-scroll-height");
    return;
  }
  const viewportHeight = window.innerHeight || document.documentElement.clientHeight || 0;
  const preferredHeight = Math.floor(viewportHeight * 0.96);
  const availableHeight = Math.max(860, preferredHeight);
  document.documentElement.style.setProperty("--detail-scroll-height", `${availableHeight}px`);
}

function ensureImageLightbox() {
  let lightbox = document.getElementById("wikiImageLightbox");
  if (lightbox) return lightbox;
  lightbox = document.createElement("div");
  lightbox.id = "wikiImageLightbox";
  lightbox.className = "wiki-image-lightbox";
  lightbox.hidden = true;
  lightbox.innerHTML = `
    <button type="button" class="wiki-image-lightbox-close" data-image-lightbox-close="true" aria-label="关闭大图">×</button>
    <figure class="wiki-image-lightbox-frame">
      <img class="wiki-image-lightbox-image" alt="" />
      <figcaption class="wiki-image-lightbox-caption"></figcaption>
    </figure>
  `;
  document.body.appendChild(lightbox);
  return lightbox;
}

function closeImageLightbox() {
  const lightbox = document.getElementById("wikiImageLightbox");
  if (!lightbox) return;
  lightbox.hidden = true;
  document.body.classList.remove("lightbox-open");
}

function openImageLightbox(src, alt = "", needsContrastBackground = false) {
  if (!src) return;
  const lightbox = ensureImageLightbox();
  const image = lightbox.querySelector(".wiki-image-lightbox-image");
  const caption = lightbox.querySelector(".wiki-image-lightbox-caption");
  image.src = src;
  image.alt = alt || "";
  image.classList.toggle("needs-contrast-bg", Boolean(needsContrastBackground));
  caption.textContent = alt || "图片大图";
  lightbox.hidden = false;
  document.body.classList.add("lightbox-open");
}

const IMAGE_CONTRAST_CACHE = new Map();

function imageNeedsContrastBackground(image) {
  const src = image.currentSrc || image.src || image.getAttribute("src") || "";
  if (!src.includes("/wiki/media/") && !src.includes("/wiki-files/media/")) return false;
  if (!image.naturalWidth || !image.naturalHeight) return false;
  if (IMAGE_CONTRAST_CACHE.has(src)) return IMAGE_CONTRAST_CACHE.get(src);

  const canvas = document.createElement("canvas");
  const width = Math.min(48, image.naturalWidth);
  const height = Math.min(48, image.naturalHeight);
  canvas.width = width;
  canvas.height = height;
  const context = canvas.getContext("2d", { willReadFrequently: true });
  if (!context) return false;

  try {
    context.clearRect(0, 0, width, height);
    context.drawImage(image, 0, 0, width, height);
    const pixels = context.getImageData(0, 0, width, height).data;
    let transparent = 0;
    let opaque = 0;
    let bright = 0;
    let dark = 0;
    for (let index = 0; index < pixels.length; index += 4) {
      const alpha = pixels[index + 3];
      if (alpha < 24) {
        transparent += 1;
        continue;
      }
      opaque += 1;
      const luminance = (pixels[index] + pixels[index + 1] + pixels[index + 2]) / 3;
      if (luminance > 210) bright += 1;
      if (luminance < 45) dark += 1;
    }

    const total = width * height;
    const result =
      opaque > 0 &&
      transparent / total > 0.25 &&
      bright / opaque > 0.65 &&
      dark / opaque < 0.2;
    IMAGE_CONTRAST_CACHE.set(src, result);
    return result;
  } catch (_error) {
    IMAGE_CONTRAST_CACHE.set(src, false);
    return false;
  }
}

function decorateImageContrastBackground(image) {
  const apply = () => {
    if (imageNeedsContrastBackground(image)) {
      image.classList.add("needs-contrast-bg");
    }
  };
  if (image.complete && image.naturalWidth) {
    apply();
  } else {
    image.addEventListener("load", apply, { once: true });
  }
}

function decoratePageImages() {
  ensureImageLightbox();
  el.pageContent.querySelectorAll("img.wiki-inline-image").forEach((image) => {
    const src = image.getAttribute("src");
    if (!src) return;
    image.dataset.lightboxSrc = src;
    image.dataset.lightboxAlt = image.getAttribute("alt") || "";
    image.classList.add("is-expandable");
    if (src.includes("/maps/")) image.classList.add("is-map-image");
    decorateImageContrastBackground(image);
  });
}

function decoratePageTables() {
  el.pageContent.querySelectorAll(".wiki-table-wrap table, .markdown-body table").forEach((table) => {
    const firstRow = table.querySelector("tr");
    const columnCount = firstRow ? firstRow.children.length : 0;
    const headerCells = table.querySelectorAll("thead th").length
      ? Array.from(table.querySelectorAll("thead th"))
      : firstRow
        ? Array.from(firstRow.children)
        : [];
    const compactHeaders = headerCells.map((cell) => (cell.textContent || "").trim().replace(/\s+/g, ""));
    const isBaseCostTable = [
      "玩家条目/刷子",
      "对应玩家文本",
      "每格材料系数",
      "建造时间与确认状态",
    ].every((header) => compactHeaders.includes(header));
    const isWalkthroughTable = [
      "关卡名称",
      "地点位置",
      "主要结构",
      "解法",
      "奖励",
      "前后置关系",
    ].every((header) => compactHeaders.includes(header));
    const columnKinds = headerCells.map((cell, index) => {
      const header = (cell.textContent || "").trim();
      const compactHeader = compactHeaders[index] || header.replace(/\s+/g, "");
      const exactLongHeaders = new Set([
        "说明",
        "摘要",
        "摘录",
        "正文",
        "效果",
        "提示",
        "样例",
        "材料文本",
        "证据",
        "来源",
        "中文文本",
        "英文文本",
        "游戏内文本",
        "游戏内文本依据",
        "游戏内说明",
        "资料库/说明",
        "游戏内提示/说明",
        "对应玩家文本",
      ]);
      const exactNameHeaders = new Set([
        "条目",
        "名称",
        "概念",
        "显示名/可见文本",
        "标题/显示文本",
        "英文显示名",
        "英文",
        "所属模块",
        "内容簇",
        "文本模块",
        "内容模块",
        "构件类型",
        "玩家条目/刷子",
      ]);
      const exactShortHeaders = new Set([
        "文本类型",
        "字段",
        "值",
        "数字/单位",
        "条目数",
        "状态",
        "数量",
        "时间",
        "每格时间",
        "类型",
        "Tag",
        "ID",
        "Key",
      ]);
      const exactMediumHeaders = new Set([
        "当前定位",
        "本库处理",
        "确认层",
        "每格材料系数",
        "建造时间与确认状态",
      ]);
      if (exactLongHeaders.has(compactHeader)) return "long";
      if (exactNameHeaders.has(compactHeader)) return "name";
      if (exactShortHeaders.has(compactHeader)) return "short";
      if (exactMediumHeaders.has(compactHeader)) return "medium";
      if (/说明|摘要|摘录|正文|效果|提示|样例|材料文本|证据|依据|来源|中文文本|英文文本/.test(header)) return "long";
      if (/^(条目|名称|概念|显示名\/可见文本|标题\/显示文本|英文显示名|所属模块|内容簇|文本模块)$/i.test(header)) return "name";
      if (/^(英文|文本类型|字段|值|数字\/单位|条目数|状态|数量|时间|每格时间|构件类型|类型|Tag|ID|Key)$/i.test(header)) return "short";
      if (/类型|状态|数量|时间|系数/.test(header)) return "short";
      if (columnCount >= 3 && index === columnCount - 1) return "long";
      return "medium";
    });
    table.classList.remove("wiki-table--two-col", "wiki-table--three-col", "wiki-table--wide", "wiki-table--content-weighted", "wiki-table--multi-long", "wiki-table--base-cost", "wiki-table--walkthrough");
    table.querySelectorAll("th, td").forEach((cell) => {
      cell.classList.remove("wiki-table-cell--short", "wiki-table-cell--name", "wiki-table-cell--medium", "wiki-table-cell--long");
    });
    if (columnCount === 2) {
      table.classList.add("wiki-table--two-col");
    } else if (columnCount === 3) {
      table.classList.add("wiki-table--three-col");
    } else if (columnCount >= 4) {
      table.classList.add("wiki-table--wide");
    }
    if (columnKinds.includes("long")) {
      table.classList.add("wiki-table--content-weighted");
    }
    if (columnKinds.filter((kind) => kind === "long").length >= 2) {
      table.classList.add("wiki-table--multi-long");
    }
    if (isBaseCostTable) {
      table.classList.add("wiki-table--base-cost");
    }
    if (isWalkthroughTable) {
      table.classList.add("wiki-table--walkthrough");
    }
    table.querySelectorAll("tr").forEach((row) => {
      Array.from(row.children).forEach((cell, index) => {
        cell.classList.add(`wiki-table-cell--${columnKinds[index] || "medium"}`);
      });
    });
  });
}

function handleDocumentKeydown(event) {
  if (event.key === "Escape") closeImageLightbox();
}

function handleDocumentClick(event) {
  const closeLightboxNode = event.target.closest("[data-image-lightbox-close]");
  if (closeLightboxNode) {
    event.preventDefault();
    closeImageLightbox();
    return;
  }

  const lightboxNode = document.getElementById("wikiImageLightbox");
  if (lightboxNode && event.target === lightboxNode) {
    event.preventDefault();
    closeImageLightbox();
    return;
  }

  const imageNode = event.target.closest("img[data-lightbox-src]");
  if (imageNode) {
    event.preventDefault();
    openImageLightbox(
      imageNode.dataset.lightboxSrc,
      imageNode.dataset.lightboxAlt || imageNode.getAttribute("alt") || "",
      imageNode.classList.contains("needs-contrast-bg")
    );
    return;
  }

  const navToggleNode = event.target.closest("[data-nav-toggle]");
  if (navToggleNode) {
    event.preventDefault();
    const nodeKey = navToggleNode.getAttribute("data-nav-toggle");
    const currentState = navToggleNode.getAttribute("aria-expanded") === "true";
    state.navExpanded[nodeKey] = !currentState;
    if (state.gameDetail) renderDirectory(state.gameDetail);
    return;
  }

  const homeNode = event.target.closest('[data-route-home="true"]');
  if (homeNode) {
    event.preventDefault();
    navigate("/wiki");
    return;
  }

  const gamePageNode = event.target.closest("[data-route-game-page]");
  if (gamePageNode) {
    event.preventDefault();
    const slug = gamePageNode.getAttribute("data-route-game");
    const page = gamePageNode.getAttribute("data-route-game-page");
    navigate(gameRoute(slug, page));
    return;
  }

  const gameNode = event.target.closest("[data-route-game]");
  if (gameNode) {
    event.preventDefault();
    const slug = gameNode.getAttribute("data-route-game");
    navigate(gameRoute(slug));
  }
}

function renderGameCards() {
  const games = state.home?.games || [];
  el.gamesMeta.textContent = `${games.length} 个游戏已收录`;
  el.gameCards.innerHTML = games.length
    ? games
        .map(
          (game) => `
            <article class="game-card ${state.selectedGame === game.slug ? "active" : ""}" data-route-game="${escapeHtml(game.slug)}">
              <div class="card-row">
                <div>
                  <h3>${escapeHtml(gameName(game))}</h3>
                  <div class="item-meta game-card-subtitle">${escapeHtml(game.name_en || game.slug || "")}</div>
                </div>
                ${game.latest_version_label ? badge(game.latest_version_label, "olive") : ""}
              </div>
              <div class="item-meta game-card-hint">打开该游戏的 Wiki 目录与阅读页</div>
            </article>
          `
        )
        .join("")
    : empty("当前还没有已收录游戏。");
}

function renderGameCards() {
  const games = state.home?.games || [];
  const groups = groupHomeGames(games);
  el.gamesMeta.textContent = `${games.length} 个游戏，分为 ${groups.length} 类`;
  el.gameCards.innerHTML = groups.length
    ? groups
        .map(
          (group) => `
            <section class="game-group">
              <div class="game-group-head">
                <div class="game-group-copy">
                  <p class="eyebrow">Game Category</p>
                  <h3>${escapeHtml(group.title)}</h3>
                </div>
                <span class="game-group-count">${group.items.length} 款</span>
              </div>
              <div class="game-card-grid">
                ${group.items
                  .map(
                    (game) => `
                      <article class="game-card ${state.selectedGame === game.slug ? "active" : ""}" data-route-game="${escapeHtml(game.slug)}">
                        <div class="card-row">
                          <div>
                            <h3>${escapeHtml(gameName(game))}</h3>
                            <div class="item-meta game-card-subtitle">${escapeHtml(game.name_en || game.slug || "")}</div>
                          </div>
                          ${game.latest_version_label ? badge(game.latest_version_label, "olive") : ""}
                        </div>
                        <div class="item-meta game-card-hint">打开该游戏的 Wiki 目录与阅读页</div>
                      </article>
                    `
                  )
                  .join("")}
              </div>
            </section>
          `
        )
        .join("")
    : empty("当前还没有已收录游戏。");
}

function renderGroupedGameCards() {
  const games = state.home?.games || [];
  const groups = groupHomeGames(games);
  el.gamesMeta.textContent = `${games.length} 款竞品，分为 ${groups.length} 类`;
  el.gameCards.innerHTML = groups.length
    ? groups
        .map(
          (group) => `
            <section class="game-group">
              <div class="game-group-head">
                <div class="game-group-copy">
                  <p class="eyebrow">Game Category</p>
                  <h3>${escapeHtml(group.title)}</h3>
                </div>
                <span class="game-group-count">${group.items.length} \u6b3e</span>
              </div>
              <div class="game-card-grid">
                ${group.items
                  .map(
                    (game) => `
                      <article class="game-card ${state.selectedGame === game.slug ? "active" : ""}" data-route-game="${escapeHtml(game.slug)}">
                        <div class="card-row">
                          <div>
                            <h3>${escapeHtml(gameName(game))}</h3>
                            <div class="item-meta game-card-subtitle">${escapeHtml(game.name_en || game.slug || "")}</div>
                          </div>
                          ${game.latest_version_label ? badge(game.latest_version_label, "olive") : ""}
                        </div>
                        <div class="item-meta game-card-hint">\u6253\u5f00\u8be5\u6e38\u620f\u7684 Wiki \u76ee\u5f55\u4e0e\u9605\u8bfb\u9875</div>
                      </article>
                    `
                  )
                  .join("")}
              </div>
            </section>
          `
        )
        .join("")
    : empty("当前还没有已收录竞品。站点框架已就绪，等待录入竞品资料。");
}

function renderRecentUpdates() {
  const items = state.home?.recent_updates || [];
  el.recentUpdates.innerHTML = items.length
    ? items
        .map(
          (item) => `
            <article class="stack-item update-brief">
              <div class="item-meta update-line">
                <span class="update-game">${escapeHtml(item.game_slug)}</span>
                <span class="update-time">${escapeHtml(formatTime(item.updated_at))}</span>
              </div>
              <div class="update-copy">${escapeHtml(item.title)}</div>
            </article>
          `
        )
        .join("")
    : empty("当前没有最近更新记录。");
}

function showcaseActions(game) {
  if (!game) return [];
  const config = HOME_SHOWCASE_CONFIG[game.slug];
  if (config?.actions?.length) {
    return config.actions.map((action) => ({
      label: action.label,
      href: gameRoute(game.slug, action.page || null),
      page: action.page || null,
    }));
  }
  return [{ label: "打开游戏页", href: gameRoute(game.slug), page: null }];
}

function renderFeaturedShowcase() {
  if (!el.featuredShowcase) return;
  const games = state.home?.games || [];
  const game = games.find((item) => item.slug === HOME_SHOWCASE_SLUG) || games[0];
  if (!game) {
    el.featuredShowcase.innerHTML = empty("当前还没有可展示的重点入口。");
    return;
  }

  const recent = (state.home?.recent_updates || []).filter((item) => item.game_slug === game.slug).slice(0, 4);
  const actions = showcaseActions(game);
  const showcaseConfig = HOME_SHOWCASE_CONFIG[game.slug];
  const summary =
    showcaseConfig?.summary || `${gameName(game)} 当前已接入 ${game.page_count || 0} 个前台页面，可从这里快速进入游戏阅读页。`;

  el.featuredShowcase.innerHTML = `
    <article class="stack-item showcase-card">
      <div class="showcase-head">
        <div class="showcase-copy">
          <div class="card-row">
            <h4>${escapeHtml(gameName(game))}</h4>
            ${game.name_en ? badge(game.name_en, "olive") : ""}
          </div>
          <div class="showcase-summary">${escapeHtml(summary)}</div>
        </div>
        <div class="showcase-metrics">
          ${badge(`${game.page_count || 0} 个前台页面`, "olive")}
          ${recent.length ? badge(`最近更新 ${recent.length} 条`) : badge("已接站", "olive")}
        </div>
      </div>
      <div class="showcase-actions">
        ${actions
          .map(
            (action) => `
              <a
                class="hero-link"
                href="${escapeHtml(action.href)}"
                data-route-game="${escapeHtml(game.slug)}"
                ${action.page ? `data-route-game-page="${escapeHtml(action.page)}"` : ""}
              >
                ${escapeHtml(action.label)}
              </a>
            `
          )
          .join("")}
      </div>
      <div class="showcase-update-list">
        ${
          recent.length
            ? recent
                .map(
                  (item) => `
                    <a
                      class="showcase-update-item"
                      href="${escapeHtml(gameRoute(game.slug, item.slug))}"
                      data-route-game="${escapeHtml(game.slug)}"
                      data-route-game-page="${escapeHtml(item.slug)}"
                    >
                      <span class="showcase-update-title">${escapeHtml(item.title)}</span>
                      <span class="item-meta">${escapeHtml(formatTime(item.updated_at))}</span>
                    </a>
                  `
                )
                .join("")
            : `<div class="empty">当前还没有可展示的最近更新。</div>`
        }
      </div>
    </article>
  `;
}

function renderLatestReport() {
  const item = state.home?.latest_report;
  if (!item) {
    el.latestReport.innerHTML = empty("报告位暂未接入。");
    return;
  }
  el.latestReport.innerHTML = `
    <article class="stack-item report-card">
      <div class="card-row">
        <div>
          <h4>${escapeHtml(item.title)}</h4>
          <div class="item-meta report-status-row">${badge(item.status === "available" ? "已接入" : "预留位", item.status === "available" ? "olive" : "rust")}</div>
        </div>
      </div>
      <div class="report-summary">${escapeHtml(item.summary)}</div>
      <div class="card-actions top-gap">
        ${item.url ? `<a class="link strong" target="_blank" rel="noreferrer" href="${item.url}">打开报告</a>` : `<span class="item-meta">当前先保留位置</span>`}
      </div>
    </article>
  `;
}

function renderUpcoming() {
  const items = state.home?.upcoming_competitors || [];
  el.upcomingList.innerHTML = items.length
    ? items
        .map(
          (item) => `
            <article class="stack-item">
              <h4>${escapeHtml(item.name)}</h4>
              <div class="item-meta">
                ${badge(item.eta || "待录入", "olive")}
                ${badge(item.status || "placeholder", "rust")}
              </div>
              <div class="item-meta">${escapeHtml(item.note || "")}</div>
            </article>
          `
        )
        .join("")
    : empty("当前未录入近期预期上线竞品。");
}

function renderSearchResults(payload) {
  const query = payload.query || el.searchInput.value.trim() || "";
  const items = (payload.results || []).filter(
    (item) => !(item.kind === "fact" && String(item.title || "").trim() === "release_date_text")
  );
  const scopeLabel = payload.game_slug ? `当前范围：${gameLabel(payload.game_slug)}` : "当前范围：整个 Wiki";

  el.searchPageTitle.textContent = query ? `“${query}” 的搜索结果` : "搜索结果";
  el.searchContext.textContent = `${scopeLabel} · 共 ${items.length} 条结果`;

  el.searchResults.innerHTML = items.length
    ? items
        .map((item) => {
          const readerUrl = resultReaderRoute(item);
          const readerPageSlug = item.slug ? normalizeResultPageSlug(item.game_slug || "", item.slug) : "";
          const resultKind = item.kind === "page" ? "阅读页" : item.kind || "result";
          return `
            <article class="stack-item result-item">
              <div class="card-row">
                <h4>${escapeHtml(item.title || item.kind)}</h4>
                ${badge(resultKind, item.kind === "page" ? "olive" : item.kind === "chunk" ? "rust" : "")}
              </div>
              <div class="item-meta">
                <span>${escapeHtml(gameLabel(item.game_slug) || "-")}</span>
              </div>
              <div class="item-meta result-snippet">${escapeHtml(item.text || "")}</div>
              <div class="card-actions top-gap">
                ${readerUrl ? `<a class="link strong" href="${escapeHtml(readerUrl)}" data-route-game="${escapeHtml(item.game_slug || "")}" data-route-game-page="${escapeHtml(readerPageSlug)}">打开阅读页</a>` : ""}
                ${!readerUrl && item.source_url ? `<a class="link" target="_blank" rel="noreferrer" href="${item.source_url}">打开来源</a>` : ""}
              </div>
            </article>
          `;
        })
        .join("")
    : empty("暂无匹配结果。");
}

function renderDetailHeader(detail) {
  const game = detail.game;
  el.detailBreadcrumbLabel.textContent = gameName(game);
  el.detailTitle.textContent = gameName(game);
  el.detailLead.textContent =
    detail.lead_summary ||
    `${gameName(game)} 当前已收录 ${detail.frontstage_page_count || game.page_count} 个前台可读页面，可从左侧目录进入各系统总览与条目页。`;
  const chips = [];
  if (game.name_en && game.name_en !== game.name_zh) chips.push(badge(game.name_en));
  if (game.latest_version_label) chips.push(badge(game.latest_version_label, "olive"));
  el.detailChips.innerHTML = chips.join("");
}

function renderDirectory(detail) {
  const sections = detail.directory_sections || [];
  el.detailDirectory.innerHTML = sections.length
    ? sections
        .map(
          (section) => `
            <section class="wiki-nav-group">
              <h3>${escapeHtml(section.title)}</h3>
              <div class="wiki-nav-list">
                ${renderDirectoryNodes(section.items || section.pages || [], detail.game.slug)}
              </div>
            </section>
          `
        )
        .join("")
    : empty("当前没有可展示的目录。");
}

function renderPageDetail(page) {
  el.pageTitle.innerHTML = page.title_html || escapeHtml(page.nav_label || page.title || "页面");
  el.pageBadges.innerHTML = page.section_title ? `${badge(page.section_title, "olive")}` : "";
  const metaParts = [];
  if (page.section_title) metaParts.push(`<span>所属栏目：${escapeHtml(page.section_title)}</span>`);
  if (page.updated_at) metaParts.push(`<span>最近更新：${escapeHtml(formatTime(page.updated_at))}</span>`);
  el.pageMeta.innerHTML = `
    ${metaParts.join("")}
  `;
  el.pageContent.innerHTML = page.content_html || empty("当前页面暂无内容。");
  el.pageContent.querySelectorAll('a[target="_blank"]').forEach((anchor) => {
    const destination = new URL(anchor.href, location.href);
    if (destination.origin === location.origin && destination.pathname.startsWith("/wiki/game/")) {
      anchor.removeAttribute("target");
    }
  });
  decoratePageTables();
  decoratePageImages();

  if (window.location.hash) {
    const target = document.getElementById(window.location.hash.slice(1));
    if (target) {
      requestAnimationFrame(() => target.scrollIntoView({ block: "start" }));
    }
  }
}

function configureSearchUpLink(gameSlug) {
  if (gameSlug) {
    el.searchUpLink.href = gameRoute(gameSlug);
    el.searchUpLink.dataset.routeGame = gameSlug;
    delete el.searchUpLink.dataset.routeHome;
  } else {
    el.searchUpLink.href = "/wiki";
    el.searchUpLink.dataset.routeHome = "true";
    delete el.searchUpLink.dataset.routeGame;
  }
  delete el.searchUpLink.dataset.routeGamePage;
}

function showView(view) {
  document.body.dataset.view = view;
  document.body.dataset.game = view === "game" ? state.selectedGame || "" : "";
  const showHome = view === "home";
  const showSearch = view === "search";
  const showDetail = view === "game";
  el.homeView.hidden = !showHome;
  el.searchView.hidden = !showSearch;
  el.detailView.hidden = !showDetail;

  if (showSearch) {
    document.title = `${el.searchPageTitle.textContent || "搜索结果"} | ${SITE_TITLE}`;
  } else if (showDetail) {
    document.title = `${gameName(state.gameDetail?.game)} | ${SITE_TITLE}`;
  } else {
    document.title = SITE_TITLE;
  }

  requestAnimationFrame(syncDetailScrollHeight);
}

async function loadHome() {
  state.home = await fetchJson(`/wiki-data/home?backend=${encodeURIComponent(state.backend)}`);
  renderGroupedGameCards();
  renderFeaturedShowcase();
  renderRecentUpdates();
  renderLatestReport();
  renderUpcoming();
}

async function loadGame(slug, requestedPage = null) {
  if (state.selectedGame !== slug) state.navExpanded = {};
  state.selectedGame = slug;
  state.searchScopeGame = slug;
  const gameRequest = fetchJson(`/wiki-data/game/${encodeURIComponent(slug)}?backend=${encodeURIComponent(state.backend)}`);
  const pageRequest = requestedPage
    ? fetchJson(
        `/wiki-data/page/${encodeURIComponent(slug)}/${encodeURIComponent(requestedPage)}?backend=${encodeURIComponent(state.backend)}`
      )
    : null;

  if (pageRequest) {
    const [gameDetail, pageDetail] = await Promise.all([gameRequest, pageRequest]);
    state.gameDetail = gameDetail;
    state.pageDetail = pageDetail;
  } else {
    state.gameDetail = await gameRequest;
    state.pageDetail = null;
  }
  renderDetailHeader(state.gameDetail);

  const targetPage = requestedPage || state.gameDetail.default_page_slug;
  state.selectedPage = targetPage;

  if (targetPage && (!state.pageDetail || state.pageDetail.slug !== targetPage)) {
    state.pageDetail = await fetchJson(
      `/wiki-data/page/${encodeURIComponent(slug)}/${encodeURIComponent(targetPage)}?backend=${encodeURIComponent(state.backend)}`
    );
  }

  if (targetPage && state.pageDetail) {
    if (state.pageDetail.canonical_slug) {
      const canonical = new URL(location.href);
      canonical.searchParams.set("page", state.pageDetail.canonical_slug);
      history.replaceState(history.state, "", canonical);
      state.selectedPage = state.pageDetail.canonical_slug;
    }
    renderPageDetail(state.pageDetail);
  } else {
    el.pageTitle.textContent = "暂无页面";
    el.pageBadges.innerHTML = "";
    el.pageMeta.innerHTML = "";
    el.pageContent.innerHTML = empty("当前游戏还没有可展示页面。");
  }

  renderDirectory(state.gameDetail);
  el.searchScopeHint.textContent = `当前默认搜索 ${gameName(state.gameDetail.game)}，你也可以回到首页搜索整个 Wiki。`;
}

async function loadSearch(query, gameSlug = "", returnTo = "/wiki") {
  state.searchScopeGame = gameSlug || null;
  state.searchReturnTo = returnTo || (gameSlug ? gameRoute(gameSlug) : "/wiki");
  state.searchPayload = query
    ? await fetchJson(
        `/wiki-data/search?q=${encodeURIComponent(query)}&limit=12&backend=${encodeURIComponent(state.backend)}&game_slug=${encodeURIComponent(gameSlug || "")}`
      )
    : { query: "", game_slug: gameSlug || null, results: [] };

  el.searchInput.value = query || "";
  el.searchScopeHint.textContent = gameSlug ? `当前默认搜索 ${gameLabel(gameSlug)}，你也可以回到首页搜索整个 Wiki。` : "当前默认搜索整个 Wiki，在游戏详情页会自动限定到对应游戏。";
  configureSearchUpLink(gameSlug);
  renderSearchResults(state.searchPayload);
}

function handleSearchBack() {
  navigate(state.searchReturnTo || (state.searchScopeGame ? gameRoute(state.searchScopeGame) : "/wiki"));
}

async function performSearch() {
  const query = el.searchInput.value.trim();
  if (!query) {
    if (routeFromLocation().view === "search") {
      state.searchPayload = { query: "", game_slug: state.searchScopeGame, results: [] };
      renderSearchResults(state.searchPayload);
      return;
    }
    return;
  }

  const route = routeFromLocation();
  const gameSlug = route.view === "search" ? route.slug || "" : route.view === "game" ? route.slug || "" : "";
  const returnTo = route.view === "search" ? route.returnTo || (gameSlug ? gameRoute(gameSlug, state.selectedPage) : "/wiki") : currentReturnRoute();
  navigate(searchRoute(query, gameSlug, returnTo));
}

async function applyRoute() {
  const route = routeFromLocation();
  if (!state.home) {
    await loadHome();
  }

  if (route.view === "search") {
    await loadSearch(route.query, route.slug || "", route.returnTo || "/wiki");
    showView("search");
    return;
  }

  if (route.view === "game" && route.slug) {
    await loadGame(route.slug, route.page);
    showView("game");
    return;
  }

  state.selectedGame = null;
  state.selectedPage = null;
  state.gameDetail = null;
  state.pageDetail = null;
  state.searchPayload = null;
  state.searchScopeGame = null;
  state.searchReturnTo = "/wiki";
  el.searchScopeHint.textContent = "当前默认搜索整个 Wiki，在游戏详情页会自动限定到对应游戏。";
  showView("home");
}

async function bootstrap() {
  try {
    el.searchButton.addEventListener("click", performSearch);
    el.searchInput.addEventListener("keydown", (event) => {
      if (event.key === "Enter") performSearch();
    });
    el.searchBackButton.addEventListener("click", handleSearchBack);
    document.addEventListener("click", handleDocumentClick);
    document.addEventListener("keydown", handleDocumentKeydown);
    window.addEventListener("popstate", () => {
      applyRoute().catch((error) => {
        el.gameCards.innerHTML = empty(`路由切换失败：${error.message}`);
      });
    });
    window.addEventListener("resize", syncDetailScrollHeight);
    await applyRoute();
  } catch (error) {
    el.gameCards.innerHTML = empty(`Wiki 门户初始化失败：${error.message}`);
    showView("home");
  }
}

bootstrap();
