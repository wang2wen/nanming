const state = {
  scenario: null,
  chapterIndex: 0,
  resources: null,
  flags: [],
  decisions: [],
  divergenceScore: 0,
  finished: false,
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
  const response = await fetch("../nanming/data/nanming/scenario.json");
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

  ids.chapterDate.textContent = chapter.date;
  ids.chapterTitle.textContent = chapter.title;
  ids.chapterId.textContent = `第 ${chapter.id} 章`;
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
  const button = document.createElement("button");
  button.className = `choice-card${index === 0 ? " selected" : ""}`;
  button.type = "button";
  button.innerHTML = `
    <h3>${index + 1}. ${escapeHtml(choice.title)}</h3>
    <p class="summary">${escapeHtml(choice.summary)}</p>
    <dl>
      ${detail("代价", choice.cost)}
      ${detail("风险", choice.risk)}
      ${detail("预期", choice.consequence_preview)}
      ${detail("参照", choice.historical_note)}
    </dl>
    <span class="commit">采纳此策</span>
  `;
  button.addEventListener("click", () => submitChoice(choice));
  return button;
}

function detail(label, value) {
  if (!value) return "";
  return `<div><dt>${label}</dt><dd>${escapeHtml(value)}</dd></div>`;
}

function submitChoice(choice) {
  if (state.finished) return;
  const chapter = currentChapter();
  const blocked = blockedReason(choice);
  if (blocked) {
    applyDeltas(choice.blocked_penalty?.resources || { "political.li_dingguo_trust": -2 });
    state.decisions.push({
      chapter_id: chapter.id,
      choice_id: choice.id,
      outcome: `方案被搁置：${blocked}`,
    });
    ids.resultText.textContent = `方案被搁置：${blocked}`;
  } else {
    const effects = choice.effects || {};
    applyDeltas(effects.resources || {});
    state.divergenceScore += effects.divergence || 0;
    (effects.flags || []).forEach((flag) => {
      if (!state.flags.includes(flag)) state.flags.push(flag);
    });
    state.decisions.push({
      chapter_id: chapter.id,
      choice_id: choice.id,
      outcome: choice.outcome,
    });
    ids.resultText.textContent = choice.outcome || "局势继续推进。";
  }

  ids.resultBox.hidden = false;
  state.chapterIndex += 1;
  render();
}

function blockedReason(choice) {
  const requires = choice.requires || {};
  for (const [path, min] of Object.entries(requires.min || {})) {
    if (getPath(state.resources, path) < min) return `${path} 低于最低需求 ${min}`;
  }
  for (const flag of requires.flags || []) {
    if (!state.flags.includes(flag)) return `缺少前置条件：${flag}`;
  }
  return null;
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
  ids.briefing.textContent = ending.text;
  ids.groups.innerHTML = "";
  addGroup("战局统计", [
    `历史偏离度：${state.divergenceScore}`,
    `关键决策数：${state.decisions.length}`,
    `可战兵力：${state.resources.military.combat_ready}`,
    `粮草余量：${state.resources.logistics.grain_tons}`,
  ]);
  ids.choices.innerHTML = "";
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

ids.restart.addEventListener("click", resetGame);
init().catch((error) => {
  ids.briefing.textContent = `界面加载失败：${error.message}`;
});
