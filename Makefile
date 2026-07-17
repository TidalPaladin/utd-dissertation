DOCUMENT := dissertation
BUILD_DIR := build
LATEXMK := latexmk
LATEXMK_FLAGS := -pdf -Werror -interaction=nonstopmode -halt-on-error -file-line-error -shell-escape -outdir=$(BUILD_DIR) -jobname=$(DOCUMENT)
CHKTEX := chktex
CHKTEX_FLAGS := -q -n1 -n2 -n8 -n9 -n10 -n12 -n13 -n17 -n24 -n29 -n44
PYTHON := uv run python
SOURCE_AUDIT := uv run --script scripts/audit_source.py
ACCESSIBILITY_AUDIT := uv run --script scripts/audit_pdf_accessibility.py
LINK_AUDIT := uv run --script scripts/audit_pdf_links.py
OGE_AUDIT := uv run --script scripts/check_oge_guidance.py
UNZIP ?= unzip

PDF := $(BUILD_DIR)/$(DOCUMENT).pdf
ACCESSIBILITY_REPORT := $(BUILD_DIR)/accessibility-audit.txt
LINK_REPORT := $(BUILD_DIR)/link-audit.tsv
OVERLEAF_ZIP := $(BUILD_DIR)/$(DOCUMENT)-overleaf.zip
FIXTURE_BUILD_DIR := $(BUILD_DIR)/accessibility-fixture
FIXTURE_PDF := $(FIXTURE_BUILD_DIR)/accessibility-fixture.pdf
FIXTURE_IMAGE_BUILD_DIR := $(BUILD_DIR)/accessibility-fixture-image
FIXTURE_IMAGE_PDF := $(FIXTURE_IMAGE_BUILD_DIR)/example-image.pdf
OWNED_TEX := main.tex $(wildcard chapters/*.tex) $(wildcard frontmatter/*.tex)
MANUSCRIPT_DIRS := chapters frontmatter figures tables tikz
MANUSCRIPT_FILES := $(sort $(shell find $(MANUSCRIPT_DIRS) -type f ! -name .git ! -path '*/.git/*' ! -path '*/build/*' ! -path '*/svg-inkscape/*' 2>/dev/null))
SOURCE_FILES := main.tex references.bib dissertation-accessibility.sty utdthesis.cls .latexmkrc $(MANUSCRIPT_FILES)
LATEX_ARTIFACT_EXTS := aux bbl blg dvi fdb_latexmk fls lof log lot out pdf toc run.xml synctex.gz
ROOT_ARTIFACTS := $(foreach ext,$(LATEX_ARTIFACT_EXTS),$(DOCUMENT).$(ext))

.PHONY: all check submission-check lint test test-unit test-accessibility-fixture audit-accessibility audit-links check-oge-guidance overleaf-zip overleaf-check init-submodules update-submodules clean clean-root-artifacts

all: $(PDF)

$(BUILD_DIR):
	mkdir -p $@

$(PDF): Makefile $(SOURCE_FILES) | $(BUILD_DIR)
	$(MAKE) clean-root-artifacts
	$(LATEXMK) $(LATEXMK_FLAGS) main.tex

lint:
	$(CHKTEX) $(CHKTEX_FLAGS) $(OWNED_TEX)
	$(SOURCE_AUDIT)

test: test-unit test-accessibility-fixture

test-unit:
	$(PYTHON) -m unittest discover -s tests -p 'test_*.py'

test-accessibility-fixture: $(FIXTURE_PDF)
	$(ACCESSIBILITY_AUDIT) --pdf $< --report $(FIXTURE_BUILD_DIR)/audit.txt

$(FIXTURE_PDF): tests/accessibility-fixture.tex tests/fixtures/example.svg dissertation-accessibility.sty $(FIXTURE_IMAGE_PDF) | $(BUILD_DIR)
	mkdir -p $(FIXTURE_BUILD_DIR)
	$(LATEXMK) -pdf -Werror -interaction=nonstopmode -halt-on-error -file-line-error -shell-escape -outdir=$(FIXTURE_BUILD_DIR) -jobname=accessibility-fixture tests/accessibility-fixture.tex

$(FIXTURE_IMAGE_PDF): tests/fixtures/example-image.tex | $(BUILD_DIR)
	mkdir -p $(FIXTURE_IMAGE_BUILD_DIR)
	$(LATEXMK) -pdf -Werror -interaction=nonstopmode -halt-on-error -file-line-error -outdir=$(FIXTURE_IMAGE_BUILD_DIR) -jobname=example-image tests/fixtures/example-image.tex

audit-accessibility: $(PDF)
	$(ACCESSIBILITY_AUDIT) --pdf $< --report $(ACCESSIBILITY_REPORT)

audit-links: $(PDF)
	$(LINK_AUDIT) --pdf $< --aux $(BUILD_DIR)/$(DOCUMENT).aux --log $(BUILD_DIR)/$(DOCUMENT).log --report $(LINK_REPORT)

check: lint test $(PDF) audit-accessibility audit-links

submission-check:
	$(MAKE) clean
	$(MAKE) check
	$(MAKE) check-oge-guidance
	$(SOURCE_AUDIT) --strict
	@printf '%s\n' 'Manual gates remain: inspect every page and margin, then obtain a Passed Accessibility Report from Adobe Acrobat Pro.'

check-oge-guidance:
	$(OGE_AUDIT)

overleaf-zip: $(PDF)
	$(PYTHON) scripts/create_overleaf_bundle.py --fls $(BUILD_DIR)/$(DOCUMENT).fls --output $(OVERLEAF_ZIP)

overleaf-check: overleaf-zip
	set -e; stage=$$(mktemp -d); trap 'rm -rf "$$stage"' EXIT; $(UNZIP) -q $(OVERLEAF_ZIP) -d "$$stage"; cd "$$stage" && mkdir -p build && $(LATEXMK) -pdf -Werror -interaction=nonstopmode -halt-on-error -file-line-error -shell-escape -outdir=build -jobname=$(DOCUMENT) main.tex

init-submodules:
	@if test -f .gitmodules; then git submodule update --init --recursive; else printf '%s\n' 'No dissertation chapter submodules are configured.'; fi

update-submodules:
	@if test -f .gitmodules; then git submodule update --init --recursive --remote --merge; else printf '%s\n' 'No dissertation chapter submodules are configured.'; fi

clean-root-artifacts:
	rm -f $(ROOT_ARTIFACTS)

clean:
	rm -f $(ROOT_ARTIFACTS)
	$(LATEXMK) -C -jobname=$(DOCUMENT) main.tex
	rm -rf $(BUILD_DIR) svg-inkscape/
