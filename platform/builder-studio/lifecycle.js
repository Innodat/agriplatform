const board = document.getElementById("delivery-rows");
const filterTabs = document.querySelectorAll("[data-view]");
const searchApps = document.querySelector(".app-search input");
const feedback = document.getElementById("delivery-status");
let chosenView = "all";
function applyFilters() {
  const apps = [...board.querySelectorAll(".delivery-app")];
  let visible = 0;
  for (const app of apps) {
    app.hidden = (chosenView !== "all" && chosenView !== app.dataset.group) ||
      !app.dataset.name.includes(searchApps.value.toLowerCase().trim());
    if (!app.hidden) visible++;
  }
  for (const tab of filterTabs) {
    tab.setAttribute("aria-pressed", tab.dataset.view === chosenView);
    tab.querySelector("b").textContent = apps.filter(app => tab.dataset.view === "all" || app.dataset.group === tab.dataset.view).length;
  }
  document.getElementById("filter-empty").hidden = visible > 0 || !apps.length;
  feedback.textContent = visible + (visible === 1 ? " application" : " applications") + " visible.";
}
for (const tab of filterTabs) tab.addEventListener("click", () => {chosenView = tab.dataset.view; applyFilters();});
searchApps.addEventListener("input", applyFilters);
document.getElementById("reset-deliveries").addEventListener("click", () => {
  searchApps.value = ""; chosenView = "all"; applyFilters(); searchApps.focus();
});
applyFilters();
function selectAppView(tab) {
  const inspector = tab.closest(".app-inspector");
  for (const choice of inspector.querySelectorAll("[data-app-view]")) {
    const selected = choice === tab;
    choice.setAttribute("aria-selected", String(selected));
    choice.tabIndex = selected ? 0 : -1;
    inspector.querySelector("#" + CSS.escape(choice.getAttribute("aria-controls"))).hidden = !selected;
  }
}
board.addEventListener("click", event => {
  const opener = event.target.closest("[data-open-timeline]");
  if (opener) {
    const tab = document.getElementById(opener.dataset.openTimeline);
    if (tab) {
      selectAppView(tab);
      const rollout = document.getElementById(opener.dataset.rollout);
      if (rollout) {
        rollout.open = true;
        rollout.querySelector("summary").focus();
        rollout.scrollIntoView({block: "nearest"});
      } else {
        tab.focus();
      }
    }
    return;
  }
  const tab = event.target.closest("[data-app-view]");
  if (tab) selectAppView(tab);
});
board.addEventListener("keydown", event => {
  const tab = event.target.closest("[data-app-view]");
  if (!tab) return;
  const tabs = [...tab.closest('[role="tablist"]').querySelectorAll("[data-app-view]")];
  const position = tabs.indexOf(tab);
  const next = {ArrowLeft: (position + tabs.length - 1) % tabs.length,
                ArrowRight: (position + 1) % tabs.length, Home: 0, End: tabs.length - 1}[event.key];
  if (next === undefined) return;
  event.preventDefault();
  selectAppView(tabs[next]);
  tabs[next].focus();
});

const refresh = document.getElementById("refresh-deliveries");
if (location.protocol === "http:" || location.protocol === "https:") {
  refresh.hidden = false;
  let busy = false;
  async function updateDeliveries(manual) {
    if (busy || (!manual && (document.hidden || document.getElementById("lifecycle").hidden))) return;
    busy = true;
    try {
      const response = await fetch("/delivery-rows", {cache: "no-store"});
      if (!response.ok) throw Error();
      const fresh = new DOMParser().parseFromString(await response.text(), "text/html").body;
      if (!fresh.querySelector(".delivery-app, .empty-deliveries")) throw Error();
      for (const openItem of board.querySelectorAll("details[open][id]")) {
        const replacement = fresh.ownerDocument.getElementById(openItem.id);
        if (replacement?.tagName === "DETAILS") replacement.open = true;
      }
      for (const selected of board.querySelectorAll('[role="tab"][aria-selected="true"]')) {
        const replacement = fresh.ownerDocument.getElementById(selected.id);
        if (replacement?.hasAttribute("data-app-view")) selectAppView(replacement);
      }
      for (const hidden of board.querySelectorAll(".delivery-app[hidden]")) {
        const replacement = fresh.ownerDocument.getElementById(hidden.id);
        if (replacement) replacement.hidden = true;
      }
      if (board.innerHTML !== fresh.innerHTML && (manual || !board.contains(document.activeElement))) {
        board.replaceChildren(...Array.from(fresh.children)); applyFilters();
      }
      refresh.textContent = "↻  Refresh";
      if (manual) feedback.textContent = "Delivery evidence refreshed.";
    } catch {
      refresh.textContent = "Retry refresh"; feedback.textContent = "Could not refresh delivery evidence.";
    } finally { busy = false; }
  }
  refresh.addEventListener("click", () => updateDeliveries(true));
  setInterval(() => updateDeliveries(false), 60000);
}
