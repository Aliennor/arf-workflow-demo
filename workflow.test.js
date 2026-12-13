const assert = require("node:assert/strict");
const test = require("node:test");
const workflow = require("./docs/workflow.js");

const input = {
  requester: "Example Building", postcode: "80331",
  category: "Heating and hot water", issue: "Check intermittent hot water.",
};

test("a complete request produces a draft and requires approval before export", () => {
  const draft = workflow.start(input);
  assert.equal(draft.state, "review");
  assert.equal(draft.draft.service.code, "HTG-02");
  assert.throws(() => workflow.asText(draft), /Approve/);
  const approved = workflow.approve(draft);
  assert.match(workflow.asText(approved), /Heating dispatch \(HTG-02\)/);
  assert.equal(draft.state, "review");
});

test("incomplete or unsupported requests stop before creating a draft", () => {
  const blocked = workflow.start({...input, postcode: "", category: "constructor"});
  assert.equal(blocked.state, "needs-input");
  assert.equal(blocked.errors.length, 2);
  assert.equal(blocked.draft, undefined);
  assert.throws(() => workflow.approve(blocked), /requires a draft/);
  assert.equal(workflow.start({...blocked.request, postcode: "80331", category: input.category}).state, "review");
});

test("an interrupted lookup resumes without replaying intake or validation", () => {
  const paused = workflow.start(input, true);
  assert.equal(paused.state, "paused");
  assert.equal(paused.draft, undefined);
  const resumed = workflow.resume(paused);
  assert.equal(resumed.state, "review");
  assert.deepEqual(resumed.trace.map(event => event.step),
    ["Intake", "Validation", "Service lookup", "Service lookup", "Draft"]);
  assert.throws(() => workflow.resume(resumed), /paused run/);
});
