---
name: release-audit
description: Give a read-only go/no-go decision for a particular release candidate, using supplied acceptance records or in-scope verification. A question asking what a release term means only needs a definition.
---

# Release audit

Identify the acceptance criteria and the user journeys the release must support. When Philip limits the review to supplied records, decide from those records alone. Attribute commands and results to the record, and name the material gaps. A working build does not clear a failure in a required user journey.

For a hands-on audit, read the acceptance and migration notes and run the relevant checks within the agreed scope. Cover clean install/build, lint/types/tests, critical paths and errors. For websites, consider responsive layout, keyboard/focus/reduced motion, metadata/canonical/languages/social/schema, forms, links/redirects, assets/performance, secrets/private-source leakage, placeholders/claims, and named rights/licenses.

Return GO, GO WITH NON-BLOCKERS, or NO-GO. Tie the decision to the evidence, distinguish supplied results from checks you ran, and say what remains unverified. Keep the review read-only.
