# AI setup source

This repository is the source for Philip's Claude and Codex setup: the working agreement, the agent roles, the grilling skill and his own catalog skills. Files under the user profile are install targets; change things here, then run `python -X utf8 sync.py` to preview and `python -X utf8 sync.py --apply` to install.

Keep it small. Do not add controllers, gates, manifests or approval steps. `archive/` is history: read it for reference, do not run it or build on it.

No client material or secrets in this repository. Do not commit or push without Philip's consent. Run `python -X utf8 -m unittest discover -s tests` after changing `sync.py`, the agreement or the roles.
