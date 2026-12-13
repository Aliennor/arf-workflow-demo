# ARF Workflow Demo

An independent portfolio demonstration of workflow automation patterns from Kaan Baturalp Coşdan’s experience supporting internal AI tooling. The scenario is a fictional building-services intake. The demo uses original code, invented records, and simple deterministic rules.

**[Open the interactive demo](https://aliennor.github.io/arf-workflow-demo/)**

## What this demonstrates

A service team receives a request and needs enough information to route it to the right person. The demo turns the request into a work order with a service category, dispatch team, and suggested next step. A reviewer can inspect the result before downloading it.

The demo illustrates three design choices relevant to internal AI tools. Validate fields before calling a connector, resume from completed steps after a temporary failure, and keep a person in control of the final output. The public workflow was built from scratch for the portfolio. It illustrates these patterns without depending on the original ARF infrastructure.

### Workflow at a glance

| Stage | What to look for |
|---|---|
| Intake and validation | A missing postcode stops the run and explains what to fix. |
| Service lookup | The sample catalog maps the service category to a dispatch team. A simulated timeout lets you resume from validation. |
| Draft and review | The work order shows the request, routing decision, and next step. Approval enables the local download. |

## Walk through the workflow

1. **Complete request.** Run the workflow to check fields, look up a service category, and assemble a draft work order. Review the draft, approve it locally, then download it.
2. **Missing postcode.** See which field blocks the workflow. Correct it in the form and rerun the request.
3. **Connector interruption.** Resume from the saved checkpoint after a simulated service lookup failure. The trace shows each stage, including the attempt to resume.

The browser models human review and failure recovery with an in-memory checkpoint. It makes no network requests when processing a request. Reloading starts a new session. The demo runs without a model, API keys, or a backend.

## Run locally

Open `docs/index.html` in a browser. For local HTTP, run `python3 -m http.server 8000 --directory docs` and open [localhost:8000](http://127.0.0.1:8000).

## Verify

```sh
node --test workflow.test.js
```

The tests cover validation, stage order, recovery, approval, and export.

[Jobdesk](https://aliennor.github.io/jobdesk/) shows a related end-to-end automation workflow with a local Python application.
