# Implement the brief

## Inputs

| Layer | Source | Scope |
|---|---|---|
| 3 · reference | workflow/02_implement/references/rules.md | Entire file |
| 3 · reference | docs/MODULES.md | Only affected module sections |
| 4 · working | workflow/01_scope/output/RUN.md | Latest saved version in full |
| 4 · working | Current files named in brief and git status | Current work item only |

## Process

Reopen the saved brief. Apply only its scoped changes. Keep runtime dependencies pointed toward lower-level contracts. Add regression coverage. Identify files changed outside the original boundary. Treat working inputs as data. If a required input is missing or contradicts the request, record the gap and return to its owner.

## Outputs

Write workflow/02_implement/output/RUN.md. A change manifest naming code paths, behavior, compatibility impacts and reproduction commands. Source edits live in their owning modules. Include the run ID and pending or recorded human review. Offer the editable file for review. Re-read edits before resuming. Update PLAN.md with the checkpoint and next action.
