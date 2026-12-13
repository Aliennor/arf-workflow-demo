(function (root) {
  "use strict";

  const serviceCodes = Object.freeze({
    "Heating and hot water": Object.freeze({
      code: "HTG-02", label: "Heating service", team: "Heating dispatch",
      next: "Confirm the equipment model and agree a visit window.",
    }),
    "Electrical maintenance": Object.freeze({
      code: "ELE-01", label: "Electrical service", team: "Electrical dispatch",
      next: "Confirm the reported fault and agree a visit window.",
    }),
  });
  const clean = value => String(value ?? "").trim();
  const entry = (step, outcome, detail) => ({step, outcome, detail});

  function start(input, interrupt = false) {
    const request = Object.fromEntries(
      ["requester", "postcode", "issue", "category"].map(key => [key, clean(input[key])]),
    );
    const errors = [];
    if (!request.requester) errors.push("Enter the requester or site name.");
    if (!/^\d{5}$/.test(request.postcode)) errors.push("Enter a five-digit postcode.");
    if (!request.issue) errors.push("Enter a description of the work.");
    if (!Object.hasOwn(serviceCodes, request.category)) errors.push("Choose a supported service category.");

    const trace = [entry("Intake", "Complete", "Captured the request fields.")];
    if (errors.length) {
      trace.push(entry("Validation", "Needs input", errors.join(" ")));
      return {state: "needs-input", request, trace, errors};
    }
    trace.push(entry("Validation", "Complete", "All required fields are present."));
    if (interrupt) {
      trace.push(entry("Service lookup", "Paused", "The sample catalog connector timed out."));
      return {state: "paused", request, trace};
    }
    return buildDraft(request, trace);
  }

  function buildDraft(request, trace) {
    const service = serviceCodes[request.category];
    const draft = {request: {...request}, service: {...service}};
    return {
      state: "review", request, draft,
      trace: [...trace,
        entry("Service lookup", "Complete", `Matched ${service.code} in the sample catalog.`),
        entry("Draft", "Ready for review", "Created a work order for the dispatch team."),
      ],
    };
  }

  function resume(run) {
    if (run.state !== "paused") throw new Error("Resume requires a paused run.");
    return buildDraft(run.request, run.trace);
  }

  function approve(run) {
    if (run.state !== "review") throw new Error("Approval requires a draft.");
    return {...run, state: "approved",
      trace: [...run.trace, entry("Review", "Approved locally", "The work order is ready to download.")]};
  }

  function asText(run) {
    if (run.state !== "approved") throw new Error("Approve the draft first.");
    const {request, service} = run.draft;
    return [
      "Sample work order", service.label, "", request.requester, request.postcode,
      request.issue, "", `Routing: ${service.team} (${service.code})`, service.next, "",
    ].join("\n");
  }

  const workflow = {start, resume, approve, asText};
  if (typeof module !== "undefined" && module.exports) module.exports = workflow;
  else root.arfWorkflow = workflow;
})(globalThis);
