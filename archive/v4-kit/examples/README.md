# Fixtures only

Media example is self-authored and has no third-party imagery/font files. Its source consent is a TEST FIXTURE, not legal/customer authorization.

```text
python workflow.py render --root examples/media --manifest examples/media/manifest.json --rights examples/media/rights.json --claims examples/media/claims.json --out <new-output-folder> --browser <chromium-path>
python workflow.py copy-check examples/copy/before.txt examples/copy/after-invalid.txt --contract examples/copy/contract.json
```

The first creates a new output dir only; the second intentionally returns BLOCKED. No paid AI call. Real projects require real evidence, protected entities and human visual/semantic review.
