# POSIX convenience targets (Windows: see README for the equivalent PowerShell commands)
PY ?= python
export PYTHONPATH := src
.PHONY: reproduce test c verify web report campaign
reproduce: ; $(PY) -m ascent.reproduce --baseline all
test: ; $(PY) -m pytest -q
c: ; $(PY) -m ascent.runtime.build --tags c548 c292 c100 orig
verify: ; $(PY) -m ascent.runtime.verify
web: ; $(PY) scripts/build_web.py
report: ; $(PY) -m ascent.report
campaign: ; $(PY) -m ascent.campaign --profile pilot --resume
