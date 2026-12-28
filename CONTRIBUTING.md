# Contributing to Catflooded

Contributions are welcome — especially new zero-dependency trend sources, sharper viral hook detectors, anti-slop rules, and battle-tested channel playbooks.

## Ground Rules

1. **Zero external dependencies:** All Python scripts in `scripts/` must run on Python 3.8+ standard library only.
2. **Evidence over hype:** Every new playbook rule or script heuristic must pass `python scripts/slop_check.py --strict`.
3. **Test everything:** Add unit tests in `tests/test_catflooded.py` and verify before opening a PR:
   ```bash
   python -m unittest discover -s tests -v
   python scripts/slop_check.py README.md --strict
   python scripts/slop_check.py SKILL.md --strict
   ```
