---
name: debug-investigation
description: Investigate technical failures when the cause is unclear, crosses component boundaries, or previous fixes did not work. Use a focused investigation; ordinary edits with an established cause do not need this method.
---

# Investigate a failure

Work inside the user's scope and current working agreement. This method adds investigation techniques, not permissions or an approval stage.

Begin with the observed mismatch: input/action, expected behavior, actual behavior and the state in which it occurs. Reproduce the failure using the smallest representative execution. If that is not possible, distinguish observed evidence from an untested hypothesis rather than claiming certainty.

Trace the failing value or state across the relevant boundaries. Compare one working case with the failing case. When behavior changes across requests, examine cache keys, mutable/shared state, normalization and the order of operations. For time-dependent behavior, compare the input's timezone and interval semantics at each boundary. Choose only techniques relevant to the failure.

State the leading explanation and what observation would disprove it. Prefer a small discriminating check to changing several plausible causes together. Capture only task data needed for that check; do not dump credentials or unrelated environment variables.

Once the explanation is supported, make the focused repair. Add a regression that fails for the observed defect and protects the intended behavior, where useful. Preserve unrelated changes and established interfaces. Verify the repaired case plus the adjacent behavior the change could break.

When attempts fail repeatedly, reassess the evidence and scope. Continue an authorized investigation when a next discriminating check is available; involve Philip when a material decision or missing information is needed. There is no fixed number of failures that automatically requires a new architecture.

At delivery, connect cause, repair and actual checks. Distinguish the bug being fixed from tests merely passing. If still unresolved, identify the remaining uncertainty and the next useful check.

No additional skill, service, document, commit or delegation is required by this method.
