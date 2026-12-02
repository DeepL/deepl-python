# Auto-merge policy for deepl-python

This repository adopts the global auto-merge policy and adds one condition:

- Arm auto-merge only when Gitar rates the merge request Low against `.gitar/config/risk.md`. Do
  not arm it for a Medium or High rating, or when the rating is missing.
