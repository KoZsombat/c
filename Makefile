PY ?= python
W  ?=

.PHONY: check check-week clean

check:
	$(PY) tools/check.py all

check-week:
	$(PY) tools/check.py weeks/$(W)

clean:
	$(PY) -c "import glob, shutil; [shutil.rmtree(p, ignore_errors=True) for p in glob.glob('weeks/*/.build') + glob.glob('projects/*/.build')]"
