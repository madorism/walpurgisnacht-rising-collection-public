"use strict";

const types = {
  interview: "采访", event_report: "活动报道", program_postscript: "节目后记",
  design_commentary: "设计说明", official_announcement: "官方公告",
  production_notes: "制作说明", statement: "发言", transcript: "转写", lead: "待补线索",
};
const languages = {ja: "日文", en: "英文", it: "意大利文"};
const reviews = {
  ai_revised: "AI 重译与校订", partial: "部分校订", inherited: "沿用旧译",
  not_compared: "未与原文对照", human_reviewed: "人工审定", unreviewed: "未校订",
};
const byId = id => document.getElementById(id);
const form = byId("filters");
const controls = ["publisher", "person", "kind", "coverage"];
const narrowLayout = window.matchMedia("(max-width: 980px)");
const explorerPanel = byId("explorer-panel");
const explorerLinks = new Map();
let data;
let view = "records";

function node(tag, text, className) {
  const element = document.createElement(tag);
  if (text) element.textContent = text;
  if (className) element.className = className;
  return element;
}

function link(text, href) {
  const anchor = node("a", text);
  anchor.href = href;
  return anchor;
}

function treeBranch(label, count, className) {
  const branch = node("details", "", className);
  const summary = node("summary", label, "tree-summary");
  const total = node("span", String(count), "tree-total");
  total.setAttribute("aria-label", `${count} 条`);
  summary.append(total);
  branch.append(summary);
  return branch;
}

function buildExplorer() {
  const tree = byId("explorer-tree");
  tree.replaceChildren();
  explorerLinks.clear();
  explorerPanel.open = !narrowLayout.matches;
  for (const [list, button] of [[data.records, "records"], [data.leads, "leads"]]) {
    const label = byId(button).textContent;
    const group = treeBranch(label, list.length, "tree-group");
    group.open = true;
    const folders = new Map();
    for (const item of list) {
      for (const publisher of item.publishers.length ? item.publishers : ["其他来源"]) {
        if (!folders.has(publisher)) folders.set(publisher, []);
        folders.get(publisher).push(item);
      }
    }
    for (const [publisher, items] of [...folders].sort(([a], [b]) => a.localeCompare(b, "zh"))) {
      const branch = treeBranch(publisher, items.length, "tree-folder");
      const files = node("ul", "", "tree-files");
      for (const item of items) {
        const li = node("li");
        const anchor = link(item.title, `#${item.id}`);
        anchor.className = "tree-file";
        anchor.addEventListener("click", () => {
          if (narrowLayout.matches) explorerPanel.open = false;
        });
        if (!explorerLinks.has(item.id)) explorerLinks.set(item.id, []);
        explorerLinks.get(item.id).push({anchor, group, branch});
        li.append(anchor);
        files.append(li);
      }
      branch.append(files);
      group.append(branch);
    }
    tree.append(group);
  }
}

function highlightExplorer(id) {
  const tree = byId("explorer-tree");
  for (const anchor of tree.querySelectorAll("[aria-current]")) anchor.removeAttribute("aria-current");
  const entries = explorerLinks.get(id) || [];
  for (const {anchor, group, branch} of entries) {
    group.open = true;
    branch.open = true;
    anchor.setAttribute("aria-current", "page");
  }
  const current = entries[0]?.anchor;
  if (current && explorerPanel.open) {
    const treeBounds = tree.getBoundingClientRect();
    const linkBounds = current.getBoundingClientRect();
    if (linkBounds.top < treeBounds.top) tree.scrollTop += linkBounds.top - treeBounds.top;
    if (linkBounds.bottom > treeBounds.bottom) tree.scrollTop += linkBounds.bottom - treeBounds.bottom;
  }
}

function normal(text) {
  return String(text ?? "").normalize("NFKC").toLocaleLowerCase();
}

function coverage(item) {
  if (item.type === "lead") return "待补";
  if (item.source && item.translation) return "原文与译文";
  if (item.translation) return "仅有中文稿";
  return item.source ? "已有原文" : "正文待补";
}

function preview(item, words) {
  const sections = [item.translation, item.source, ...(item.notes || [])].filter(Boolean);
  if (!sections.length) return "";
  const match = sections.find(section => words.some(word => normal(section).includes(word)));
  const text = (match || sections[0]).replace(/\s+/g, " ").trim();
  const index = words.map(word => normal(text).indexOf(word)).find(position => position >= 0);
  const start = Math.max(0, (index ?? 0) - 38);
  const end = start + 140;
  return (start ? "…" : "") + text.slice(start, end) + (end < text.length ? "…" : "");
}

function updateFilters() {
  const entries = data[view];
  const lists = {
    publisher: entries.flatMap(item => item.publishers),
    person: entries.flatMap(item => item.people),
    kind: entries.map(item => item.type),
  };
  for (const [name, values] of Object.entries(lists)) {
    const select = byId(name);
    const previous = select.value;
    select.length = 1;
    for (const value of [...new Set(values)].sort((a, b) => a.localeCompare(b, "zh"))) {
      select.add(new Option(name === "kind" ? types[value] || value : value, value));
    }
    if ([...select.options].some(option => option.value === previous)) select.value = previous;
  }
  for (const name of ["person", "kind", "coverage"]) {
    byId(name).disabled = view === "leads";
    byId(name).closest("label").hidden = view === "leads";
  }
  for (const name of ["records", "leads"]) byId(name).setAttribute("aria-pressed", String(view === name));
}

function renderResults() {
  const values = Object.fromEntries(controls.map(name => [name, byId(name).value]));
  const words = normal(byId("query").value).trim().split(/\s+/).filter(Boolean);
  const matches = data[view].filter(item =>
    (!values.publisher || item.publishers.includes(values.publisher)) &&
    (view === "leads" || ((!values.person || item.people.includes(values.person)) &&
      (!values.kind || item.type === values.kind) &&
      (!values.coverage || (values.coverage === "both" ? item.source && item.translation : !item.source && item.translation)))) &&
    words.every(word => item.searchText.includes(word))
  );
  byId("count").textContent = `显示 ${matches.length} / ${data[view].length} 条`;
  const list = byId("results");
  list.replaceChildren();
  if (!matches.length) list.append(node("li", "没有符合条件的资料。试试缩短关键词或清除筛选。", "empty"));
  for (const item of matches) {
    const row = node("li", "", "result");
    const title = node("h2");
    title.append(link(item.title, `#${item.id}`));
    row.append(
      node("p", [...item.publishers, types[item.type] || item.type, coverage(item)].join(" · "), "meta"),
      title,
    );
    if (item.people.length) row.append(node("p", item.people.join("、"), "meta"));
    row.append(node("p", preview(item, words), "preview"));
    list.append(row);
  }
}

function safeUrl(value) {
  try {
    return ["http:", "https:"].includes(new URL(value).protocol);
  } catch {
    return false;
  }
}

function appendText(container, body) {
  container.replaceChildren();
  for (const line of body.split(/\r?\n/)) {
    const trimmed = line.trim();
    if (!trimmed) continue;
    const section = trimmed.match(/^#{1,6}\s+(.+)/);
    container.append(node(section ? "h2" : "p", section ? section[1] : trimmed));
  }
}

function renderDetail(item) {
  const detail = byId("detail");
  const header = node("h1", item.title);
  header.tabIndex = -1;
  detail.replaceChildren(link("返回资料列表", "#"), node("p", [...item.publishers, item.id, coverage(item)].join(" · "), "meta"), header);
  detail.firstElementChild.className = "back";
  if (item.originalTitle) detail.append(node("p", item.originalTitle, "meta"));
  const credits = [item.people.join("、"), item.byline ? `署名 ${item.byline}` : "", item.date].filter(Boolean);
  if (credits.length) detail.append(node("p", credits.join(" · "), "meta"));
  if (item.peopleHint) detail.append(node("p", `旧清单人物线索（待核）${item.peopleHint}`, "meta"));
  const primary = item.urls.find(safeUrl) || item.translationInfo?.url;
  const citation = [item.publishers.join("／"), item.originalTitle || item.title, item.date, item.id, primary].filter(Boolean).join("｜");
  const copy = node("button", "复制引用", "quiet");
  copy.type = "button";
  const feedback = node("p", "", "feedback");
  feedback.setAttribute("role", "status");
  copy.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(citation);
      feedback.replaceChildren("引用已复制。");
    } catch {
      const field = node("textarea");
      field.value = citation;
      field.readOnly = true;
      field.setAttribute("aria-label", "引用文本");
      feedback.replaceChildren(field);
      field.select();
    }
  });
  detail.append(copy, feedback);
  const body = node("article", "", "reader-text");
  const toolbar = node("div", "", "reader-tools");
  const variants = [
    ["简体中文", item.translation, "zh-Hans"],
    [`${languages[item.language] || "刊载"}原文`, item.source, item.language],
  ].filter(([, content]) => content);
  for (const [label, content, language] of variants) {
    const button = node("button", label, "switch");
    button.type = "button";
    button.setAttribute("aria-pressed", "false");
    button.addEventListener("click", () => {
      for (const sibling of toolbar.children) sibling.setAttribute("aria-pressed", String(sibling === button));
      body.lang = language || "";
      appendText(body, content);
    });
    toolbar.append(button);
  }
  if (variants.length) {
    detail.append(toolbar, body);
    toolbar.firstElementChild.click();
  }
  const notes = node("section", "", "reader-notes");
  notes.append(node("h2", "出处与资料状态"));
  if (item.status) notes.append(node("p", [coverage(item), reviews[item.status.review]].filter(Boolean).join(" · ")));
  for (const note of [item.translationInfo?.note, item.translationInfo?.review_note, ...item.notes].filter(Boolean)) notes.append(node("p", note));
  const urls = node("ul");
  const referenced = item.urls.map((url, index) => [url, item.type === "lead" ? `线索来源 ${index + 1}` : `刊载链接 ${index + 1}`]);
  if (item.translationInfo?.url) referenced.push([item.translationInfo.url, "已有译文出处"]);
  for (const [url, label] of referenced) {
    if (!safeUrl(url)) continue;
    const li = node("li");
    const anchor = link(label, url);
    anchor.target = "_blank";
    anchor.rel = "noopener noreferrer";
    li.append(anchor);
    urls.append(li);
  }
  if (urls.children.length) notes.append(urls);
  detail.append(notes);
  header.focus({preventScroll: true});
}

function route() {
  const id = location.hash.slice(1);
  const entry = [...data.records, ...data.leads].find(item => item.id === id);
  byId("browse").hidden = Boolean(entry);
  byId("detail").hidden = !entry;
  highlightExplorer(entry?.id);
  if (entry) {
    renderDetail(entry);
    window.scrollTo(0, 0);
  } else {
    renderResults();
  }
}

async function start() {
  const response = await fetch("api/catalog");
  if (!response.ok) throw new Error("Catalog unavailable");
  data = await response.json();
  buildExplorer();
  for (const item of [...data.records, ...data.leads]) {
    item.searchText = normal([
      item.id, item.title, item.originalTitle, item.byline, ...item.publishers, ...item.people,
      item.peopleHint, ...item.notes, item.source, item.translation, types[item.type],
    ].filter(Boolean).join("\n"));
  }
  form.addEventListener("submit", event => event.preventDefault());
  form.addEventListener("input", renderResults);
  byId("clear-filters").addEventListener("click", () => {
    form.reset();
    renderResults();
    byId("query").focus();
  });
  for (const name of ["records", "leads"]) {
    byId(name).addEventListener("click", () => {
      view = name;
      updateFilters();
      renderResults();
    });
  }
  window.addEventListener("hashchange", route);
  updateFilters();
  route();
}

start().catch(() => {
  byId("count").textContent = "读取资料失败。请从资料库启动阅览服务后刷新页面。";
  byId("explorer-tree").replaceChildren(node("p", "目录读取失败。", "explorer-loading"));
});
