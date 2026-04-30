document.addEventListener("DOMContentLoaded", () => {
  const status = document.getElementById("status");
  status.innerText = "Active";

  loadHistory();

  document.getElementById("clear").addEventListener("click", () => {
    chrome.storage.local.set({ threatHistory: [] }, loadHistory);
  });
});

// ---------------- LOAD ----------------
function loadHistory() {
  chrome.storage.local.get(["threatHistory"], (result) => {
    const history = result.threatHistory || [];
    const container = document.getElementById("history");

    container.innerHTML = "";

    if (!history.length) {
      container.innerHTML = "<p>No threats yet</p>";
      return;
    }

    history.slice().reverse().forEach(item => {
      const div = document.createElement("div");

      div.className = `card ${getClass(item.level)}`;

      div.innerHTML = `
        <b>${item.level}</b> (${item.threat})
        <br> ${item.category}
        <br><small>${item.text}</small>
        <br><small>${new Date(item.time).toLocaleString()}</small>
      `;

      container.appendChild(div);
    });
  });
}

// ---------------- STYLE CLASS ----------------
function getClass(level) {
  level = level.toLowerCase();

  if (level === "low" || level === "mild") return "low";
  if (level === "moderate") return "moderate";
  return "high";
}