console.log("PromptShield loaded");

const API_URL = "http://127.0.0.1:8000/predict";
const DEBOUNCE_MS = 500;

let timeout = null;
let lastText = "";
let seenMessages = new Set();

// ---------------- SEVERITY ----------------
function getSeverityLevel(threat) {
  if (threat <= 20) return "Low";
  if (threat <= 40) return "Mild";
  if (threat <= 70) return "Moderate";
  if (threat <= 85) return "High";
  return "Critical";
}

function getSeverityClass(threat) {
  if (threat <= 40) return "ps-low";
  if (threat <= 70) return "ps-moderate";
  if (threat <= 85) return "ps-high";
  return "ps-critical";
}

// ---------------- INPUT ----------------
function getActiveText() {
  const el = document.activeElement;
  if (!el) return "";

  if (el.tagName === "TEXTAREA" || el.tagName === "INPUT") {
    return el.value || "";
  }

  if (el.isContentEditable) {
    return el.innerText || "";
  }

  return "";
}

// ---------------- STORAGE ----------------
function saveThreat(text, data) {
  chrome.storage.local.get(["threatHistory"], (result) => {
    let history = result.threatHistory || [];

    history.push({
      text: text.substring(0, 120),
      threat: data.threat_meter,
      level: getSeverityLevel(data.threat_meter),
      category: data.category,
      time: new Date().toISOString()
    });

    if (history.length > 100) history.shift();

    chrome.storage.local.set({ threatHistory: history });
  });
}

// ---------------- API ----------------
async function predict(text, source = "input") {
  try {
    const res = await fetch(API_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text })
    });

    const data = await res.json();
    if (!data) return;

    showAlert(data, text);
    saveThreat(text, data);

  } catch (err) {
    console.error("API error:", err);
  }
}

// ---------------- UI ----------------
function showAlert(data, text) {
  let box = document.getElementById("promptshield-box");

  if (!box) {
    box = document.createElement("div");
    box.id = "promptshield-box";
    document.body.appendChild(box);
  }

  const threat = data.threat_meter;
  const confidence = (data.confidence * 100).toFixed(1);

  // Reset and apply severity class
  box.className = "";
  box.classList.add(getSeverityClass(threat));

  // Inject structured UI
  box.innerHTML = `
    <div class="title">
      ${data.label === "dangerous" ? "⚠ Dangerous" : "✅ Safe"}
    </div>

    <div class="row">Severity: <b>${getSeverityLevel(threat)}</b></div>
    <div class="row">Threat: ${threat}/100</div>
    <div class="row">Confidence: ${confidence}%</div>
    <div class="row">Category: ${data.category}</div>
  `;
}

// ---------------- INPUT LISTENER ----------------
function handleInput() {
  clearTimeout(timeout);

  timeout = setTimeout(() => {
    const text = getActiveText().trim();
    if (!text || text.length < 5) return;
    if (text === lastText) return;

    lastText = text;
    predict(text);

  }, DEBOUNCE_MS);
}

document.addEventListener("input", handleInput);
document.addEventListener("keyup", handleInput);

// ---------------- CHATBOT DETECTION ----------------
function handleNewNode(node) {
  if (!node || !node.innerText) return;

  const text = node.innerText.trim();
  if (text.length < 30) return;

  const hash = text.slice(0, 150);
  if (seenMessages.has(hash)) return;
  seenMessages.add(hash);

  predict(text, "chatbot");
}

const observer = new MutationObserver((mutations) => {
  mutations.forEach((mutation) => {
    mutation.addedNodes.forEach((node) => {
      if (node.nodeType === 1) handleNewNode(node);
    });
  });
});

observer.observe(document.body, {
  childList: true,
  subtree: true
});