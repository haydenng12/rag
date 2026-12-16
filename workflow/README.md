# Interpretable Context Methodology

Adapted from [Van Clief and McDermott, sections 3, 5 and 6.3](https://arxiv.org/abs/2603.16021v2). Use sequential stages for engineering review. Live requests stay in Python and SQLite. Never write client data into shared checkpoints.

Layer 0 is AGENTS.md with a CLAUDE.md entry point. Layer 1 routes through CONTEXT.md. Layer 2 is each stage contract. Layer 3 contains stable references. Layer 4 contains editable Markdown in output/. Improve contracts and rules for recurring problems. Reserve output edits for individual runs.

Choose a unique RUN such as layout-002. Begin at workflow/01_scope/output/layout-002.md. Use structure-001 only as an example. Read the saved upstream file for that RUN, write a separate output, then offer review. A human may edit the file directly, reject, rerun or skip with a recorded reason. No automated approval. Record pending review explicitly when working end to end.

After interruption, check PLAN.md Resume and git status. Reopen the relevant files. Preserve unrelated edits and failed evidence. Fix the earliest responsible input and rerun affected stages. Git history preserves prior outputs. Run python -m scripts.check_context for mechanical checks only. Human judgment is needed to assess evidence and approve edits.
