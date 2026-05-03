const state = {
  scenario: null,
  chapterIndex: 0,
  resources: null,
  flags: [],
  decisions: [],
  divergenceScore: 0,
  finished: false,
  selectedChoiceIndex: 0,
  lastReport: null,
};

const RESOURCE_LABELS = {
  "military.combat_ready": "可战兵力",
  "military.morale": "士气",
  "logistics.grain_tons": "粮草",
  "logistics.silver_taels": "白银",
  "political.court_trust": "朝廷信任",
  "political.li_dingguo_trust": "李定国信任",
  "political.sun_kewang_hostility": "孙可望敌意",
  "political.zheng_chenggong_cooperation": "郑氏协作",
};

const FLAG_LABELS = {
  logistics_prepared: "前期粮道已整备",
  elite_preserved: "桂林阶段保存精锐",
  li_zheng_channel: "已打通联郑声气",
  sun_contained: "孙可望掣肘被压低",
};

const ids = {
  chapterDate: document.getElementById("chapter-date"),
  chapterTitle: document.getElementById("chapter-title"),
  chapterId: document.getElementById("chapter-id"),
  troops: document.getElementById("res-troops"),
  grain: document.getElementById("res-grain"),
  silver: document.getElementById("res-silver"),
  morale: document.getElementById("res-morale"),
  briefing: document.getElementById("briefing-text"),
  groups: document.getElementById("briefing-groups"),
  choices: document.getElementById("choice-grid"),
  resultBox: document.getElementById("result-box"),
  resultText: document.getElementById("result-text"),
  currentTime: document.getElementById("current-time"),
  durationHint: document.getElementById("duration-hint"),
  advance: document.getElementById("advance-btn"),
  save: document.getElementById("save-btn"),
  load: document.getElementById("load-btn"),
  restart: document.getElementById("restart-btn"),
  meters: {
    li: document.getElementById("m-li"),
    sun: document.getElementById("m-sun"),
    court: document.getElementById("m-court"),
    zheng: document.getElementById("m-zheng"),
  },
  bars: {
    li: document.getElementById("bar-li"),
    sun: document.getElementById("bar-sun"),
    court: document.getElementById("bar-court"),
    zheng: document.getElementById("bar-zheng"),
  },
};

async function init() {
  const response = await fetch("../nanming/data/nanming/scenario.json", { cache: "no-store" });
  state.scenario = await response.json();
  resetGame();
}

function resetGame() {
  state.chapterIndex = 0;
  state.resources = structuredClone(state.scenario.initial_state.resources);
  state.flags = [...(state.scenario.initial_state.flags || [])];
  state.decisions = [];
  state.divergenceScore = state.scenario.initial_state.divergence_score || 0;
  state.finished = false;
  state.selectedChoiceIndex = 0;
  state.lastReport = null;
  ids.resultBox.hidden = true;
  render();
}

function render() {
  const chapter = currentChapter();
  renderResources();
  renderRelations();

  if (!chapter) {
    renderEnding();
    return;
  }

  state.selectedChoiceIndex = Math.min(state.selectedChoiceIndex, chapter.choices.length - 1);
  ids.chapterDate.textContent = chapter.date;
  ids.chapterTitle.textContent = chapter.title;
  ids.chapterId.textContent = `第 ${chapter.id} 章`;
  ids.currentTime.textContent = chapter.current_time || chapter.date;
  ids.briefing.textContent = chapter.briefing;
  ids.groups.innerHTML = "";

  addGroup("章节目标", chapter.objectives);
  addGroup("历史压力", chapter.pressures);
  addGroup("待决事项", chapter.pending_items);
  addGroup("历史参照", chapter.historical_actual ? [chapter.historical_actual] : null);

  ids.choices.innerHTML = "";
  chapter.choices.forEach((choice, index) => {
    ids.choices.appendChild(choiceCard(choice, index));
  });
  renderCommandState();
  renderReport();
}

function currentChapter() {
  return state.scenario.chapters[state.chapterIndex] || null;
}

function renderResources() {
  const res = state.resources;
  ids.troops.textContent = res.military.combat_ready.toLocaleString("zh-CN");
  ids.grain.textContent = res.logistics.grain_tons.toLocaleString("zh-CN");
  ids.silver.textContent = res.logistics.silver_taels.toLocaleString("zh-CN");
  ids.morale.textContent = res.military.morale;
}

function renderRelations() {
  const pol = state.resources.political;
  setMeter("li", pol.li_dingguo_trust);
  setMeter("sun", pol.sun_kewang_hostility);
  setMeter("court", pol.court_trust);
  setMeter("zheng", pol.zheng_chenggong_cooperation);
}

function setMeter(key, value) {
  ids.meters[key].textContent = value;
  ids.bars[key].style.width = `${Math.max(0, Math.min(100, value))}%`;
}

function addGroup(title, items) {
  if (!items || !items.length) return;
  const group = document.createElement("section");
  group.className = "brief-group";
  const heading = document.createElement("h3");
  heading.textContent = title;
  const list = document.createElement("ul");
  items.forEach((item) => {
    const li = document.createElement("li");
    li.textContent = item;
    list.appendChild(li);
  });
  group.append(heading, list);
  ids.groups.appendChild(group);
}

function choiceCard(choice, index) {
  const blockers = choiceBlockers(choice);
  const isSelected = index === state.selectedChoiceIndex;
  const button = document.createElement("button");
  button.className = `choice-card${isSelected ? " selected" : ""}${blockers.length ? " risky" : ""}`;
  button.type = "button";
  button.innerHTML = `
    <h3>${index + 1}. ${escapeHtml(choice.title)}</h3>
    <p class="summary">${escapeHtml(choice.summary)}</p>
    <p class="viability ${blockers.length ? "warn" : "ready"}">${escapeHtml(viabilityText(blockers))}</p>
    <dl>
      ${detail("耗时", durationLabel(choice))}
      ${detail("代价", choice.cost)}
      ${detail("风险", choice.risk)}
      ${detail("预期", choice.consequence_preview)}
    </dl>
    <span class="commit">${commitLabel(isSelected, blockers)}</span>
    ${isSelected ? `<small class="selection-help">${escapeHtml(selectionHelp(blockers))}</small>` : ""}
  `;
  button.addEventListener("click", () => selectChoice(index));
  return button;
}

function detail(label, value) {
  if (!value) return "";
  return `<div><dt>${label}</dt><dd>${escapeHtml(value)}</dd></div>`;
}

function selectChoice(index) {
  state.selectedChoiceIndex = index;
  render();
}

function renderCommandState() {
  const chapter = currentChapter();
  if (!chapter || state.finished) {
    ids.durationHint.textContent = "战局已结";
    ids.advance.textContent = "战局终了";
    ids.advance.disabled = true;
    return;
  }
  const choice = chapter.choices[state.selectedChoiceIndex];
  const blockers = choiceBlockers(choice);
  ids.durationHint.textContent = blockers.length
    ? `预检未通过：${blockers[0]}`
    : `预计耗时 ${durationLabel(choice)} / 本章窗口 ${chapter.time_limit_months || "?"} 个月`;
  ids.advance.textContent = blockers.length ? `仍要提交：${choice.title}` : `执行：${choice.title}`;
  ids.advance.disabled = false;
}

function submitSelectedChoice() {
  const chapter = currentChapter();
  if (!chapter) return;
  submitChoice(chapter.choices[state.selectedChoiceIndex]);
}

function submitChoice(choice) {
  if (state.finished) return;
  const chapter = currentChapter();
  const blocked = blockedReason(choice);
  const before = structuredClone(state.resources);
  if (blocked) {
    applyDeltas(choice.blocked_penalty?.resources || { "political.li_dingguo_trust": -2 });
    const record = {
      chapter_id: chapter.id,
      choice_id: choice.id,
      outcome: `方案被搁置：${blocked}`,
    };
    state.decisions.push(record);
    state.lastReport = buildReport(chapter, choice, record.outcome, before, true);
  } else {
    const effects = choice.effects || {};
    applyDeltas(effects.resources || {});
    state.divergenceScore += effects.divergence || 0;
    (effects.flags || []).forEach((flag) => {
      if (!state.flags.includes(flag)) state.flags.push(flag);
    });
    const record = {
      chapter_id: chapter.id,
      choice_id: choice.id,
      outcome: choice.outcome,
    };
    state.decisions.push(record);
    state.lastReport = buildReport(chapter, choice, record.outcome || "局势继续推进。", before, false);
  }

  state.selectedChoiceIndex = 0;
  ids.resultBox.hidden = false;
  state.chapterIndex += 1;
  render();
}

function buildReport(chapter, choice, outcome, before, blocked) {
  return {
    title: `${chapter.title} / ${choice.title}`,
    outcome,
    blocked,
    timeSpent: durationLabel(choice),
    fromTime: chapter.current_time || chapter.date,
    toTime: nextChapterTime(),
    historicalActual: chapter.historical_actual || "",
    historicalNote: choice.historical_note || "",
    divergenceDelta: choice.effects?.divergence || 0,
    changes: resourceChanges(before, state.resources),
    divergence: state.divergenceScore,
    flags: [...state.flags],
  };
}

function resourceChanges(before, after) {
  return Object.entries(RESOURCE_LABELS)
    .map(([path, label]) => {
      const delta = getPath(after, path) - getPath(before, path);
      return { label, delta };
    })
    .filter((item) => item.delta !== 0);
}

function renderReport() {
  if (!state.lastReport) {
    ids.resultBox.hidden = true;
    return;
  }
  ids.resultBox.hidden = false;
  const changeText = state.lastReport.changes.length
    ? `<ul class="delta-list">${state.lastReport.changes
        .map((item) => `<li><span>${escapeHtml(item.label)}</span><b class="${item.delta > 0 ? "up" : "down"}">${formatDelta(item.delta)}</b></li>`)
        .join("")}</ul>`
    : `<p class="muted-report">没有直接资源变化。</p>`;
  ids.resultText.innerHTML = `
    <strong>${escapeHtml(state.lastReport.title)}</strong>
    <em>时间推进：${escapeHtml(state.lastReport.fromTime)} → ${escapeHtml(state.lastReport.toTime)}（耗时 ${escapeHtml(state.lastReport.timeSpent)}）</em>
    <span>${escapeHtml(state.lastReport.outcome)}</span>
    ${changeText}
    <section class="review-grid">
      ${reviewBlock("史实参照", state.lastReport.historicalActual)}
      ${reviewBlock("复盘判断", state.lastReport.historicalNote)}
    </section>
    <em>历史偏离：+${state.lastReport.divergenceDelta} / 累计 ${state.lastReport.divergence}</em>
  `;
}

function reviewBlock(title, text) {
  if (!text) return "";
  return `<article><b>${escapeHtml(title)}</b><p>${escapeHtml(text)}</p></article>`;
}

function durationLabel(choice) {
  const months = choice.duration_months || 1;
  if (months < 1) return "数日";
  if (months === 1) return "1 个月";
  return `${months} 个月`;
}

function nextChapterTime() {
  const next = state.scenario.chapters[state.chapterIndex + 1];
  if (!next) return "结局";
  return next.current_time || next.date;
}

function blockedReason(choice) {
  return choiceBlockers(choice)[0] || null;
}

function choiceBlockers(choice) {
  const requires = choice.requires || {};
  const blockers = [];
  for (const [path, min] of Object.entries(requires.min || {})) {
    const current = getPath(state.resources, path);
    if (current < min) {
      blockers.push(`${resourceLabel(path)}不足（需 ${min}，现 ${current}）`);
    }
  }
  for (const flag of requires.flags || []) {
    if (!state.flags.includes(flag)) {
      blockers.push(`缺少前置条件：${flagLabel(flag)}`);
    }
  }
  return blockers;
}

function viabilityText(blockers) {
  if (!blockers.length) return "预检：可执行";
  return `预检：条件不足 - ${blockers[0]}`;
}

function commitLabel(isSelected, blockers) {
  if (!isSelected) return blockers.length ? "有风险" : "选定此策";
  return blockers.length ? "待复核" : "待执行";
}

function selectionHelp(blockers) {
  if (!blockers.length) return "已选定，请点击右下角执行";
  return "条件不足，仍可提交但会被搁置";
}

function resourceLabel(path) {
  return RESOURCE_LABELS[path] || path;
}

function flagLabel(flag) {
  return FLAG_LABELS[flag] || flag;
}

function applyDeltas(deltas) {
  Object.entries(deltas).forEach(([path, delta]) => {
    const parts = path.split(".");
    const key = parts.pop();
    let target = state.resources;
    parts.forEach((part) => {
      target = target[part];
    });
    target[key] = clamp(path, target[key] + delta);
  });
}

function getPath(source, path) {
  return path.split(".").reduce((value, key) => value[key], source);
}

function clamp(path, value) {
  const floor = Math.max(0, value);
  if (path.startsWith("political.") || path === "military.morale") {
    return Math.min(100, floor);
  }
  return floor;
}

function renderEnding() {
  const ending = evaluateEnding();
  state.finished = true;
  ids.chapterDate.textContent = "结局";
  ids.chapterTitle.textContent = ending.name;
  ids.chapterId.textContent = "终章";
  ids.currentTime.textContent = "结局";
  ids.briefing.textContent = ending.text;
  ids.groups.innerHTML = "";
  addGroup("战局统计", [
    `历史偏离度：${state.divergenceScore}`,
    `关键决策数：${state.decisions.length}`,
    `可战兵力：${state.resources.military.combat_ready}`,
    `粮草余量：${state.resources.logistics.grain_tons}`,
  ]);
  ids.choices.innerHTML = "";
  renderCommandState();
  renderReport();
}

function saveGame() {
  localStorage.setItem(
    "nanming-web-save",
    JSON.stringify({
      chapterIndex: state.chapterIndex,
      resources: state.resources,
      flags: state.flags,
      decisions: state.decisions,
      divergenceScore: state.divergenceScore,
      finished: state.finished,
      selectedChoiceIndex: state.selectedChoiceIndex,
      lastReport: state.lastReport,
    })
  );
  ids.resultBox.hidden = false;
  ids.resultText.innerHTML = "<strong>存档</strong><span>已写入浏览器本地存档。</span>";
}

function loadGame() {
  const raw = localStorage.getItem("nanming-web-save");
  if (!raw) {
    ids.resultBox.hidden = false;
    ids.resultText.innerHTML = "<strong>读档</strong><span>尚未发现浏览器本地存档。</span>";
    return;
  }
  const save = JSON.parse(raw);
  state.chapterIndex = save.chapterIndex;
  state.resources = save.resources;
  state.flags = save.flags;
  state.decisions = save.decisions;
  state.divergenceScore = save.divergenceScore;
  state.finished = save.finished;
  state.selectedChoiceIndex = save.selectedChoiceIndex || 0;
  state.lastReport = save.lastReport || null;
  render();
}

function evaluateEnding() {
  const endings = state.scenario.endings;
  const res = state.resources;
  const troops = res.military.combat_ready;
  const morale = res.military.morale;
  const grain = res.logistics.grain_tons;
  const liTrust = res.political.li_dingguo_trust;
  const sunHostility = res.political.sun_kewang_hostility;
  const zheng = res.political.zheng_chenggong_cooperation;

  if (
    troops >= 52000 &&
    morale >= 70 &&
    grain >= 2200 &&
    liTrust >= 82 &&
    sunHostility <= 82 &&
    zheng >= 45 &&
    state.flags.includes("li_zheng_channel")
  ) {
    return endings.tier_3;
  }
  if (troops >= 39000 && morale >= 55 && liTrust >= 70 && sunHostility <= 75) {
    return endings.tier_2;
  }
  return endings.tier_1;
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function formatDelta(value) {
  return value > 0 ? `+${value}` : `${value}`;
}

ids.advance.addEventListener("click", submitSelectedChoice);
ids.save.addEventListener("click", saveGame);
ids.load.addEventListener("click", loadGame);
ids.restart.addEventListener("click", resetGame);
init().catch((error) => {
  ids.briefing.textContent = `界面加载失败：${error.message}`;
});
