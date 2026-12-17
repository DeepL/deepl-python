# Auto-approval policy for deepl-python

This repository adopts the global policy unchanged. It removes no allowed class and adds no deny
rule.

As a review-by-risk pilot repository (`pilot/risk-intent`), Gitar rates each merge request against
`.gitar/config/risk.md`. Gitar approves a Low or Medium rating and leaves a High rating for human
review. `.gitar/config/merge.md` limits auto-merge to a Low rating.
