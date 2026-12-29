const form = document.querySelector("#divination-form");
const timestampInput = document.querySelector("#timestamp");
const methodTimeButton = document.querySelector("#method-time");
const methodObjectButton = document.querySelector("#method-object");
const methodSoundButton = document.querySelector("#method-sound");
const methodTextButton = document.querySelector("#method-text");
const methodLifeButton = document.querySelector("#method-life");
const methodLostButton = document.querySelector("#method-lost");
const timeFields = document.querySelector("#time-fields");
const numberFields = document.querySelector("#number-fields");
const objectFields = document.querySelector("#object-fields");
const soundFields = document.querySelector("#sound-fields");
const textFields = document.querySelector("#text-fields");
const lifeFields = document.querySelector("#life-fields");
const lostFields = document.querySelector("#lost-fields");
const lostItemName = document.querySelector("#lost-item-name");
const lostLastSeen = document.querySelector("#lost-last-seen");
const lostTheft = document.querySelector("#lost-theft");
const lostMethod = document.querySelector("#lost-method");
const lostNumberFields = document.querySelector("#lost-number-fields");
const lostNumberA = document.querySelector("#lost-number-a");
const lostNumberB = document.querySelector("#lost-number-b");
const lostNumberC = document.querySelector("#lost-number-c");
const objectCount = document.querySelector("#object-count");
const contextCount = document.querySelector("#context-count");
const soundCount = document.querySelector("#sound-count");
const pauseCount = document.querySelector("#pause-count");
const divinationText = document.querySelector("#divination-text");
const strokeCount = document.querySelector("#stroke-count");
const movingCount = document.querySelector("#moving-count");
const lifeCode = document.querySelector("#life-code");
const useNowButton = document.querySelector("#use-now");
const clearTimeButton = document.querySelector("#clear-time");
const statusEl = document.querySelector("#status");
const sessionIdEl = document.querySelector("#session-id");
const movingLineEl = document.querySelector("#moving-line");
const grid = document.querySelector("#hexagram-grid");
const chronologyList = document.querySelector("#chronology-list");
const bodyUseList = document.querySelector("#body-use-list");
const elementList = document.querySelector("#element-list");
const hexagramCheck = document.querySelector("#hexagram-check");
const saveInterpretation = document.querySelector("#save-interpretation");
const askAi = document.querySelector("#ask-ai");
const ruleInterpretation = document.querySelector("#rule-interpretation");
const manualInterpretation = document.querySelector("#manual-interpretation");
const scriptureEvidence = document.querySelector("#scripture-evidence");
const exportJsonButton = document.querySelector("#export-json");
const outcomeText = document.querySelector("#outcome-text");
const outcomeTags = document.querySelector("#outcome-tags");
const saveOutcome = document.querySelector("#save-outcome");
const readingOutput = document.querySelector("#reading-output");
const readingSource = document.querySelector("#reading-source");
const aiStatus = document.querySelector("#ai-status");
const aiModelSelect = document.querySelector("#ai-model");
const readingProfileSelect = document.querySelector("#reading-profile");

let currentSessionId = null;
let currentPayload = null;
let usingNow = true;
let activeMethod = "time";

const TRIGRAM_ELEMENTS = {
  "乾": "金",
  "兌": "金",
  "離": "火",
  "震": "木",
  "巽": "木",
  "坎": "水",
  "艮": "土",
  "坤": "土",
};

const ELEMENT_GENERATES = {
  "木": "火",
  "火": "土",
  "土": "金",
  "金": "水",
  "水": "木",
};

const ELEMENT_CONTROLS = {
  "木": "土",
  "土": "水",
  "水": "火",
  "火": "金",
  "金": "木",
};

function pad(value) {
  return String(value).padStart(2, "0");
}

function datetimeLocalValue(date) {
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}T${pad(date.getHours())}:${pad(date.getMinutes())}`;
}

function setNow() {
  timestampInput.value = datetimeLocalValue(new Date());
  usingNow = true;
  useNowButton.classList.add("active");
  clearTimeButton.classList.remove("active");
}

function setMethod(method) {
  activeMethod = method;
  const isTime = method === "time";
  const isLife = method === "life";
  const isLost = method === "lost";
  const isNumber = ["object", "sound", "text"].includes(method);
  timeFields.classList.toggle("hidden", !isTime);
  numberFields.classList.toggle("hidden", !isNumber);
  lifeFields.classList.toggle("hidden", !isLife);
  lostFields.classList.toggle("hidden", !isLost);
  objectFields.classList.toggle("hidden", method !== "object");
  soundFields.classList.toggle("hidden", method !== "sound");
  textFields.classList.toggle("hidden", method !== "text");

  [
    [methodTimeButton, "time"],
    [methodObjectButton, "object"],
    [methodSoundButton, "sound"],
    [methodTextButton, "text"],
    [methodLifeButton, "life"],
    [methodLostButton, "lost"],
  ].forEach(([button, value]) => {
    const active = method === value;
    button.classList.toggle("active", active);
    button.classList.toggle("ghost-button", !active);
    button.classList.toggle("secondary-button", active);
  });
}

function renderLostItem(payload) {
  const lost = payload.lost_item_interpretation || payload.hexagram_result.lost_item_interpretation;
  renderResult(payload);
  readingSource.textContent = "失物問卦";
  readingOutput.innerHTML = `
    <article class="reading-card wide">
      <span class="label">失物總論</span>
      <h3>${lost.summary}</h3>
      <p>體卦 ${lost.body_trigram}，用卦 ${lost.use_trigram}，體用關係「${lost.relation}」。</p>
      <p>${lost.relation_note}</p>
    </article>
    <article class="reading-card">
      <span class="label">定位卦</span>
      <h3>${lost.location_trigram} · ${lost.location_hint.direction}</h3>
      <p>${lost.location_hint.classical_places.join("、")}</p>
    </article>
    <article class="reading-card">
      <span class="label">規則信度</span>
      <h3>${Math.round(Number(lost.confidence || 0) * 100)}%</h3>
      <p>${lost.confidence_note}</p>
    </article>
    <article class="reading-card wide">
      <span class="label">現代場所提示</span>
      <div class="tag-cloud">${lost.location_hint.modern_hints.map((item) => `<span>${item}</span>`).join("")}</div>
    </article>
    <article class="reading-card wide">
      <span class="label">搜尋 checklist</span>
      ${renderList(lost.search_actions)}
    </article>
    <article class="reading-card wide">
      <span class="label">警示與插件邊界</span>
      ${renderList(lost.warnings)}
    </article>
  `;
}

function renderLifeNumber(payload) {
  currentSessionId = null;
  currentPayload = payload;
  const archetype = payload.archetype || {};
  statusEl.textContent = "生命靈數已分析";
  sessionIdEl.textContent = "靈數";
  movingLineEl.textContent = `靈數 ${payload.life_number}`;
  grid.innerHTML = `
    <article class="life-overview" style="--life-color: ${archetype.hex || "#8b6b3f"}">
      <span class="label">天賦靈數原型</span>
      <div class="life-number">${payload.life_number}</div>
      <h3>${archetype.title || "生命原型"}</h3>
      <p>${archetype.symbol || ""}</p>
    </article>
  `;
  renderDataList(chronologyList, [
    ["輸入符碼", payload.input],
    ["提取數字", (payload.digits || []).join("")],
    ["第一層加總", payload.digit_sum],
    ["演算法", payload.algorithm_version],
  ]);
  renderDataList(bodyUseList, [
    ["能量共振色", archetype.color],
    ["心理語言標記", archetype.marker],
    ["系統定位", "生命靈數為自我觀察工具，不參與起卦演算"],
  ]);
  renderDataList(elementList, [
    ["原型特質", archetype.traits],
    ["陰影提醒", archetype.shadow],
    ["身心提醒", archetype.wellbeing],
  ]);
  hexagramCheck.textContent = "靈數模式";
  scriptureEvidence.innerHTML = `
    <article class="evidence-card primary">
      <span class="label">核心人格特質</span>
      <h3>${archetype.title || ""}</h3>
      <p>${archetype.traits || ""}</p>
    </article>
    <article class="evidence-card">
      <span class="label">負面陰影與防禦</span>
      <h3>${archetype.marker || ""}</h3>
      <p>${archetype.shadow || ""}</p>
    </article>
    <article class="evidence-card">
      <span class="label">身心壓力傾向</span>
      <h3>${archetype.color || ""}</h3>
      <p>${archetype.wellbeing || ""}</p>
    </article>
    <article class="evidence-card">
      <span class="label">策略指南</span>
      <h3>${archetype.symbol || ""}</h3>
      <p>${archetype.advice || ""}</p>
    </article>
  `;
  readingSource.textContent = "生命靈數";
  readingOutput.innerHTML = `
    <article class="reading-card wide">
      <span class="label">生命密碼總論</span>
      <h3>${payload.life_number} 號：${archetype.title || ""}</h3>
      <p>${archetype.traits || ""}</p>
    </article>
    <article class="reading-card">
      <span class="label">陰影與防禦</span>
      <h3>${archetype.marker || ""}</h3>
      <p>${archetype.marker_desc || ""}</p>
    </article>
    <article class="reading-card">
      <span class="label">能量共振色</span>
      <h3 style="color: ${archetype.hex || "var(--bronze)"}">${archetype.color || ""}</h3>
      <p>${archetype.symbol || ""}</p>
    </article>
    <article class="reading-card wide">
      <span class="label">e世代策略指南</span>
      <p>${archetype.advice || ""}</p>
    </article>
    <article class="reading-card wide">
      <span class="label">使用提醒</span>
      <p>${payload.disclaimer || ""}</p>
    </article>
  `;
  saveInterpretation.disabled = true;
  askAi.disabled = true;
  ruleInterpretation.disabled = true;
  exportJsonButton.disabled = false;
  saveOutcome.disabled = true;
}

function localIsoFromInput(value) {
  if (!value || usingNow) return new Date().toISOString();
  return value.length === 16 ? `${value}:00` : value;
}

function linePattern(lines) {
  return lines
    .map((line, index) => ({ line, lineNo: index + 1 }))
    .reverse()
    .map(({ line, lineNo }) => {
      const trigramPart = lineNo >= 4 ? "upper" : "lower";
      const label = `第 ${lineNo} 爻，${line ? "陽爻" : "陰爻"}`;
      return `<span class="yao-row ${trigramPart}" data-line-no="${lineNo}" aria-label="${label}"><span class="line-no">${lineNo}</span><span class="yao ${line ? "yang" : "yin"}"></span></span>`;
    })
    .join("");
}

function hexCard(label, item, tone = "") {
  return `
    <article class="hex-card ${tone}">
      <div class="card-kicker">${label}</div>
      <div class="line-diagram" data-upper="${item.upper_num}" data-lower="${item.lower_num}">
        <span class="trigram-tag upper-tag">${item.upper_name}上卦</span>
        ${linePattern(item.lines || [])}
        <span class="trigram-tag lower-tag">${item.lower_name}下卦</span>
      </div>
      <div class="hex-meta">
        <span class="hex-symbol">${item.symbol || ""}</span>
        <div>
          <h3>${item.name}</h3>
          <p>${item.upper_name}上 ${item.lower_name}下 · 第 ${item.index} 卦</p>
        </div>
      </div>
    </article>
  `;
}

function renderDataList(target, entries) {
  target.innerHTML = entries
    .map(([label, value]) => `<dt>${label}</dt><dd>${value ?? "—"}</dd>`)
    .join("");
}

function elementRelation(bodyElement, useElement) {
  if (bodyElement === useElement) {
    return ["比和", "體用同氣，較容易形成共識，但仍要看動爻位置與現實條件。"];
  }
  if (ELEMENT_GENERATES[bodyElement] === useElement) {
    return ["體生用", "自身付出較多，宜衡量資源消耗與承擔是否值得。"];
  }
  if (ELEMENT_GENERATES[useElement] === bodyElement) {
    return ["用生體", "外部條件能回補自身，較利於得到支援或回應。"];
  }
  if (ELEMENT_CONTROLS[bodyElement] === useElement) {
    return ["體克用", "自身能制約外部條件，適合主動管理與設界線。"];
  }
  if (ELEMENT_CONTROLS[useElement] === bodyElement) {
    return ["用克體", "外部壓力較強，宜保守評估與降低風險。"];
  }
  return ["未定", "需回到卦辭、動爻與問題脈絡綜合判斷。"];
}

function validateDisplayedHexagram(item) {
  const lines = item.lines || [];
  const validLines = lines.length === 6 && lines.every((line) => line === 0 || line === 1);
  const hasPair = Number.isInteger(item.upper_num) && Number.isInteger(item.lower_num);
  return validLines && hasPair;
}

function renderList(items) {
  if (!items || !items.length) return "<p>尚無資料。</p>";
  return `<ul>${items.map((item) => `<li>${item}</li>`).join("")}</ul>`;
}

function renderLayerWeights(items) {
  if (!items || !items.length) return "<p>尚無文獻層級資料。</p>";
  return `<div class="layer-grid">${items.map((item) => `
    <section class="layer-item">
      <div>
        <strong>${item.label}</strong>
        <p>${item.description}</p>
      </div>
      <span>${Math.round(Number(item.weight || 0) * 100)}%</span>
    </section>
  `).join("")}</div>`;
}

function renderMethodBoundary(boundary) {
  if (!boundary) return "<p>尚無流派邊界資料。</p>";
  return `
    <div class="method-boundary">
      <h3>${boundary.label || "流派規則"}</h3>
      <div class="boundary-columns">
        <section>
          <strong>本流派可用</strong>
          ${renderList(boundary.allowed || [])}
        </section>
        <section>
          <strong>不可混用/需降階</strong>
          ${renderList(boundary.limits || [])}
        </section>
      </div>
    </div>
  `;
}

function renderReadingPriority(priority) {
  if (!priority) return "<p>尚無讀卦優先序。</p>";
  return `
    <h3>${priority.label || priority.policy || "讀卦優先序"}</h3>
    ${renderList(priority.steps || [])}
  `;
}

function renderConfidence(confidence) {
  if (!confidence) return "<p>信度正常，尚無額外提醒。</p>";
  const level = confidence.level === "reduced" ? "信度下修" : "一般信度";
  return `
    <div class="confidence-pill ${confidence.level === "reduced" ? "reduced" : ""}">
      ${level}
      <small>同題既有 ${confidence.repeated_question_count_before_this_session || 0} 次</small>
    </div>
    ${renderList(confidence.warnings || [])}
  `;
}

function renderClassicalTags(tags) {
  if (!tags) return "<p>此卦尚未補入專門經典標籤，先使用六十四卦通用資料。</p>";
  return `
    <blockquote>${tags.quote}</blockquote>
    <div class="tag-cloud">${(tags.tags || []).map((tag) => `<span>${tag}</span>`).join("")}</div>
    <p>${tags.guidance || ""}</p>
  `;
}

function renderHexagramKnowledge(profile) {
  if (!profile) return "<p>此卦尚未補入完整主旨資料。</p>";
  return `
    <h3>${profile.chapter_group || ""} · 本卦主旨</h3>
    <p>${profile.gist_summary || ""}</p>
    <p><strong>風險：</strong>${profile.risk_note || ""}</p>
    <div class="tag-cloud">${(profile.tags || []).map((tag) => `<span>${tag}</span>`).join("")}</div>
    ${renderList((profile.recommended_actions || []).map((item) => `建議行動：${item}`))}
  `;
}

function renderReading(payload, sourceLabel) {
  const data = payload.interpretation || payload;
  const facts = data.facts || {};
  const reading = data.interpretation || {};
  const knowledge = reading.hexagram_knowledge || {};
  readingSource.textContent = sourceLabel;
  readingOutput.innerHTML = `
    <article class="reading-card wide advice-hero">
      <span class="label">這卦在說什麼</span>
      <h3>${reading.summary || "解讀已生成"}</h3>
      <p>${knowledge.gist_summary || reading.hexagram_theme || ""}</p>
    </article>
    <article class="reading-card wide">
      <span class="label">現在先做什麼</span>
      ${renderList((knowledge.recommended_actions || []).map((item) => `先做：${item}`).concat((reading.practical_guidance || []).slice(0, 3)))}
    </article>
    <article class="reading-card">
      <span class="label">要小心</span>
      <h3>${knowledge.risk_note || "依動爻與體用再判斷"}</h3>
      <p>${reading.body_use_assessment || ""}</p>
    </article>
    <article class="reading-card">
      <span class="label">關鍵位置</span>
      <h3>動爻第 ${facts.moving_line || "—"} 爻</h3>
      <p>${reading.moving_line_focus || ""}</p>
    </article>
    <details class="reading-card wide inline-advanced">
      <summary>展開完整解卦資料</summary>
      <div class="advanced-reading-grid">
        <section>
          <span class="label">互變錯綜</span>
          ${renderList(reading.derived_hexagram_views)}
        </section>
        <section>
          <span class="label">六十四卦主題庫</span>
          ${renderHexagramKnowledge(reading.hexagram_knowledge)}
        </section>
        <section>
          <span class="label">文獻層級</span>
          ${renderLayerWeights(reading.source_layer_weights)}
        </section>
        <section>
          <span class="label">流派邊界</span>
          ${renderMethodBoundary(reading.method_boundary)}
        </section>
        <section>
          <span class="label">讀卦優先序</span>
          ${renderReadingPriority(reading.reading_priority)}
        </section>
        <section>
          <span class="label">信度</span>
          ${renderConfidence(reading.confidence)}
        </section>
        <section>
          <span class="label">經典標籤</span>
          ${renderClassicalTags(reading.classical_tags)}
        </section>
        <section>
          <span class="label">不確定處</span>
          ${renderList(data.uncertainties)}
        </section>
        <section>
          <span class="label">引用資料</span>
          ${renderEvidence(data.scripture_evidence)}
        </section>
      </div>
    </details>
  `;
}

function renderEvidence(items) {
  if (!items || !items.length) return "<p>尚無引用資料。</p>";
  return `<div class="citation-list">${items.slice(0, 6).map((item) => `
    <section>
      <strong>${item.title || item.scope}</strong>
      <p>${item.text || ""}</p>
      <small>${item.source || ""}</small>
    </section>
  `).join("")}</div>`;
}

async function renderScriptureEvidence(result) {
  const baseIndex = result.base_hexagram.index;
  let hexagram = null;
  try {
    const response = await fetch(`/api/v1/hexagrams/${baseIndex}`);
    if (response.ok) hexagram = await response.json();
  } catch (error) {
    hexagram = null;
  }

  const movingLine = result.moving_line;
  const lineText = hexagram?.line_texts?.find((item) => item.line_no === movingLine);
  const commentaryCount = hexagram?.commentaries?.length || 0;
  scriptureEvidence.innerHTML = `
    <article class="evidence-card primary">
      <span class="label">本卦</span>
      <h3>${result.base_hexagram.name}</h3>
      <p>${result.base_hexagram.upper_name}上 ${result.base_hexagram.lower_name}下，動爻第 ${movingLine} 爻。${hexagram?.knowledge_profile?.gist_summary || ""}</p>
    </article>
    <article class="evidence-card">
      <span class="label">動爻經文</span>
      <h3>第 ${movingLine} 爻</h3>
      <p>${lineText?.line_text || "此爻辭尚待於後台校訂。MVP 已建立資料欄位，可補入不同版本經文與注解。"}</p>
    </article>
    <article class="evidence-card">
      <span class="label">互卦視角</span>
      <h3>${result.mutual_hexagram.name}</h3>
      <p>${result.mutual_pair.special_rule_applied ? "本卦為乾或坤，依特例取變卦互卦。" : "依本卦二至四爻為下互、三至五爻為上互。"}</p>
    </article>
    <article class="evidence-card">
      <span class="label">六十四卦知識庫</span>
      <h3>${commentaryCount} 筆注解</h3>
      <p>風險：${hexagram?.knowledge_profile?.risk_note || "待後台補充"}。AI 僅能讀取 deterministic 結果與經文，不參與卦象計算。</p>
    </article>
  `;
}

function exportCurrentPayload() {
  if (!currentPayload) return;
  const blob = new Blob([JSON.stringify(currentPayload, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = `meihua-divination-${currentPayload.id}.json`;
  link.click();
  URL.revokeObjectURL(url);
}

function renderResult(payload) {
  const result = payload.hexagram_result;
  const chronology = payload.derived_chronology;
  currentSessionId = payload.id;
  currentPayload = payload;

  statusEl.textContent = "卦案已建立";
  sessionIdEl.textContent = payload.id.slice(0, 8);
  movingLineEl.textContent = `動爻 ${result.moving_line}`;

  grid.innerHTML = [
    hexCard("本卦", result.base_hexagram, "primary"),
    hexCard("變卦", result.changed_hexagram),
    hexCard("互卦", result.mutual_hexagram),
    hexCard("錯卦", result.wrong_hexagram),
    hexCard("綜卦", result.zong_hexagram),
  ].join("");

  if (chronology && payload.normalized_time_input) {
    renderDataList(chronologyList, [
      ["農曆年支", `${chronology.lunar_year_branch}年 · 數 ${chronology.lunar_year_num}`],
      ["農曆月日", `${chronology.lunar_month_num}月 ${chronology.lunar_day_num}日`],
      ["地支時辰", `${chronology.hour_branch}時 · 數 ${chronology.hour_num}`],
      ["閏月", chronology.is_leap_month ? "是" : "否"],
      ["時區", payload.normalized_time_input.tzid],
      ["曆法模式", payload.normalized_time_input.calendar_mode],
    ]);
  } else {
    renderDataList(chronologyList, [
      ["起卦模式", payload.method],
      ["時間輸入", "此法不以民用時間為主數"],
      ["來源", payload.source_event?.source || payload.source_event?.policy || "已保存於 source_event"],
    ]);
  }

  renderDataList(bodyUseList, [
    ["體卦", result.body_use.body_trigram],
    ["用卦", result.body_use.use_trigram],
    ["體用規則", result.body_use.policy],
    ["互卦特例", result.mutual_pair.special_rule_applied ? "乾坤無互，取變卦互" : "本卦二至五爻取互"],
    ["上卦/下卦", `${result.upper_trigram_num} / ${result.lower_trigram_num}`],
    ["總數/動爻數", result.input_numbers.total_sum || result.input_numbers.moving_seed || "已保存於 input_numbers"],
  ]);

  const bodyElement = TRIGRAM_ELEMENTS[result.body_use.body_trigram] || "未定";
  const useElement = TRIGRAM_ELEMENTS[result.body_use.use_trigram] || "未定";
  const [relation, relationNote] = elementRelation(bodyElement, useElement);
  renderDataList(elementList, [
    ["體卦五行", `${result.body_use.body_trigram} · ${bodyElement}`],
    ["用卦五行", `${result.body_use.use_trigram} · ${useElement}`],
    ["體用關係", relation],
    ["判讀提示", relationNote],
    ["象意元素", "天、地、水、火、土作為畫面象徵；五行判讀仍依木火土金水。"],
  ]);

  const allHexagramsValid = [
    result.base_hexagram,
    result.changed_hexagram,
    result.mutual_hexagram,
    result.wrong_hexagram,
    result.zong_hexagram,
  ].every(validateDisplayedHexagram);
  hexagramCheck.textContent = allHexagramsValid ? "卦畫資料已校驗" : "卦畫資料異常";

  renderScriptureEvidence(result);
  saveInterpretation.disabled = false;
  askAi.disabled = false;
  ruleInterpretation.disabled = false;
  exportJsonButton.disabled = false;
  saveOutcome.disabled = false;
}

async function createInterpretation(engineType) {
  if (!currentSessionId) return;
  statusEl.textContent = engineType === "rule" ? "規則解卦中" : "AI 摘要中";
  const response = await fetch(`/api/v1/divinations/${currentSessionId}/interpretations`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      engine_type: engineType,
      model_name: aiModelSelect.value || undefined,
      profile: readingProfileSelect.value || "humanized",
    }),
  });
  const payload = await response.json();
  if (!response.ok) {
    statusEl.textContent = engineType === "rule" ? "規則解卦失敗" : "AI 摘要失敗";
    return;
  }
  const sourceLabel = engineType === "rule"
    ? "規則解卦"
    : (payload.interpretation?.uncertainties || []).some((item) => String(item).includes("AI"))
      ? "規則備援"
      : "本地 AI";
  renderReading(payload, sourceLabel);
  manualInterpretation.value = JSON.stringify(payload.interpretation || payload, null, 2);
  statusEl.textContent = engineType === "rule" ? "規則解卦已生成" : "AI 摘要已生成";
}

function clearReadingLoading() {
  readingSource.textContent = "生成中";
  readingOutput.innerHTML = `
    <article class="empty-state">正在產生解卦建議...</article>
  `;
}

useNowButton.addEventListener("click", () => {
  setNow();
});

clearTimeButton.addEventListener("click", () => {
  usingNow = false;
  useNowButton.classList.remove("active");
  clearTimeButton.classList.add("active");
  timestampInput.focus();
});

timestampInput.addEventListener("change", () => {
  usingNow = false;
  useNowButton.classList.remove("active");
  clearTimeButton.classList.add("active");
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  statusEl.textContent = "起卦中";
  const formData = new FormData(form);
  let body = {
    question: formData.get("question"),
  };
  let endpoint = `/api/v1/divinations/${activeMethod}`;
  if (activeMethod === "life") {
    const response = await fetch("/api/v1/numerology/life-code", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code: lifeCode.value }),
    });
    const payload = await response.json();
    if (!response.ok) {
      statusEl.textContent = payload.message || payload.error || "生命靈數分析失敗";
      return;
    }
    renderLifeNumber(payload);
    return;
  }
  if (activeMethod === "lost") {
    const numbers = [lostNumberA.value, lostNumberB.value, lostNumberC.value]
      .filter(Boolean)
      .map((value) => Number(value));
    const response = await fetch("/api/v1/divinations/lost-item", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        question_text: formData.get("question"),
        item_name: lostItemName.value,
        theft_suspected: lostTheft.value,
        last_seen_context: lostLastSeen.value,
        method: lostMethod.value,
        numbers,
        timestamp: localIsoFromInput(formData.get("timestamp")),
        tzid: formData.get("tzid") || "Asia/Taipei",
      }),
    });
    const payload = await response.json();
    if (!response.ok) {
      statusEl.textContent = payload.message || payload.error || "失物問卦失敗";
      return;
    }
    renderLostItem(payload);
    return;
  }
  if (activeMethod === "time") {
    body = {
      ...body,
      timestamp: localIsoFromInput(formData.get("timestamp")),
      tzid: formData.get("tzid") || "Asia/Taipei",
    };
  } else {
    body = {
      ...body,
      timestamp: localIsoFromInput(formData.get("timestamp")),
      tzid: formData.get("tzid") || "Asia/Taipei",
      moving_count: movingCount.value ? Number(movingCount.value) : undefined,
    };
    if (activeMethod === "object") {
      body.object_count = Number(objectCount.value);
      body.context_count = contextCount.value ? Number(contextCount.value) : undefined;
    }
    if (activeMethod === "sound") {
      body.sound_count = Number(soundCount.value);
      body.pause_count = pauseCount.value ? Number(pauseCount.value) : undefined;
    }
    if (activeMethod === "text") {
      body.text = divinationText.value;
      body.stroke_count = strokeCount.value ? Number(strokeCount.value) : undefined;
    }
  }
  const response = await fetch(endpoint, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const payload = await response.json();
  if (!response.ok) {
    statusEl.textContent = payload.message || payload.error || "起卦失敗";
    return;
  }
  renderResult(payload);
  clearReadingLoading();
  createInterpretation("rule").catch(() => {
    statusEl.textContent = "卦象已完成，解卦建議暫時無法產生。";
  });
});

methodTimeButton.addEventListener("click", () => setMethod("time"));
methodObjectButton.addEventListener("click", () => setMethod("object"));
methodSoundButton.addEventListener("click", () => setMethod("sound"));
methodTextButton.addEventListener("click", () => setMethod("text"));
methodLifeButton.addEventListener("click", () => setMethod("life"));
methodLostButton.addEventListener("click", () => setMethod("lost"));
lostMethod.addEventListener("change", () => {
  lostNumberFields.classList.toggle("hidden", lostMethod.value === "meihua_time");
});

saveInterpretation.addEventListener("click", async () => {
  if (!currentSessionId) return;
  const response = await fetch(`/api/v1/divinations/${currentSessionId}/interpretations`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      engine_type: "manual",
      interpretation: manualInterpretation.value,
    }),
  });
  statusEl.textContent = response.ok ? "解讀已保存" : "解讀保存失敗";
});

ruleInterpretation.addEventListener("click", () => createInterpretation("rule"));

askAi.addEventListener("click", async () => {
  createInterpretation("ollama");
});

saveOutcome.addEventListener("click", async () => {
  if (!currentSessionId) return;
  const tags = outcomeTags.value
    .split(",")
    .map((item) => item.trim())
    .filter(Boolean);
  const response = await fetch(`/api/v1/divinations/${currentSessionId}/outcomes`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      outcome_text: outcomeText.value,
      tags,
    }),
  });
  statusEl.textContent = response.ok ? "後驗已保存" : "後驗保存失敗";
  if (response.ok) {
    outcomeText.value = "";
    outcomeTags.value = "";
  }
});

exportJsonButton.addEventListener("click", exportCurrentPayload);

async function loadAiStatus() {
  try {
    const response = await fetch("/api/v1/ai/status");
    const payload = await response.json();
    aiModelSelect.innerHTML = (payload.catalog || [])
      .map((model) => {
        const installed = (payload.installed_models || []).includes(model.id);
        const marker = installed ? "已安裝" : model.tier === "light" ? "輕量" : "建議";
        const selected = model.id === payload.model ? "selected" : "";
        return `<option value="${model.id}" ${selected}>${model.label} · ${marker}</option>`;
      })
      .join("");
    aiStatus.textContent = payload.enabled
      ? `本地 AI：已啟用 ${payload.model}`
      : `本地 AI：未啟用，可用 ${payload.free_local_default}`;
  } catch (error) {
    aiStatus.textContent = "本地 AI：狀態讀取失敗";
  }
}

setNow();
loadAiStatus();
