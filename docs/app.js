"use strict";

const byId = id => document.getElementById(id);
const form = byId("intake");
const scenario = byId("scenario");
const actions = ["resume", "approve", "download"];
const defaults = {
  requester: "Linden Court, Building B",
  postcode: "80331",
  category: "Heating and hot water",
  issue: "Hot water is intermittent in three apartments. The site manager can provide access on weekday mornings.",
};

const states = {
  "needs-input": ["Needs information", run => run.errors.join(" ")],
  paused: ["Paused", () => "The sample catalog timed out. Resume from the completed validation step."],
  review: ["Ready for review", () => "Check the work order and service assignment before approving."],
  approved: ["Approved locally", () => "Download the reviewed work order."],
};

let current = null;

function render() {
  const state = current?.state;
  const [label, message] = states[state] ?? ["Ready to run", () => "Run the sample to see the service assignment and draft."];
  byId("status").textContent = label;
  byId("status").dataset.state = state ?? "idle";
  byId("message").textContent = message(current);
  const draft = current?.draft;
  byId("draft").hidden = !draft;
  if (draft) {
    byId("service").textContent = draft.service.label;
    byId("site").textContent = `${draft.request.requester}, ${draft.request.postcode}`;
    byId("team").textContent = `${draft.service.team} · ${draft.service.code}`;
    byId("problem").textContent = draft.request.issue;
    byId("next").textContent = draft.service.next;
  }
  actions.forEach((action, index) => {
    byId(action).hidden = state !== ["paused", "review", "approved"][index];
  });
  byId("trace-empty").hidden = Boolean(current);
  byId("steps").replaceChildren(...(current?.trace ?? []).map(event => {
    const item = document.createElement("li");
    const title = document.createElement("strong");
    title.textContent = `${event.step} · ${event.outcome}`;
    const detail = document.createElement("span");
    detail.textContent = event.detail;
    item.append(title, detail);
    return item;
  }));
}

function loadScenario() {
  for (const [field, value] of Object.entries(defaults)) {
    form.elements[field].value = field === "postcode" && scenario.value === "missing" ? "" : value;
  }
  current = null;
  render();
}

scenario.addEventListener("change", loadScenario);
form.addEventListener("input", event => {
  if (event.target === scenario || !current) return;
  current = null;
  render();
});
form.addEventListener("submit", event => {
  event.preventDefault();
  current = arfWorkflow.start(Object.fromEntries(new FormData(form)), scenario.value === "interrupt");
  render();
});
byId("resume").addEventListener("click", () => {
  current = arfWorkflow.resume(current);
  render();
  byId("approve").focus();
});
byId("approve").addEventListener("click", () => {
  current = arfWorkflow.approve(current);
  render();
  byId("download").focus();
});
byId("download").addEventListener("click", () => {
  const url = URL.createObjectURL(new Blob([arfWorkflow.asText(current)], {type: "text/plain"}));
  const link = document.createElement("a");
  link.href = url;
  link.download = "sample-work-order.txt";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});

loadScenario();
