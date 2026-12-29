PY ?= python3

all: font
font:                 ## build the font and copy it into the site
	cd font && $(PY) build.py Garden && cp Garden.woff2 ../docs/
	$(PY) tools/stamp.py
test: font            ## random writing against a plain Python version
	cd font && $(PY) check.py Garden.ttf 4000
serve:
	$(PY) -m http.server -d docs 8000
.PHONY: all font test serve
