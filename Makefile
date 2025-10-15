# Makefile
SHELL := /usr/bin/env bash
IN_DIR ?= docs
OUT_DIR ?= out_utf8

.PHONY: prepare_texts check_pandoc clean_texts

check_pandoc:
	@command -v pandoc >/dev/null 2>&1 || { \
		echo "❌ pandoc не найден. Установи: https://pandoc.org/installing.html"; exit 1; }

prepare_texts: check_pandoc
	@mkdir -p "$(OUT_DIR)"
	@echo "▶ Конвертирую *.rtf из '$(IN_DIR)' → '$(OUT_DIR)' через pandoc…"
	@find "$(IN_DIR)" -type f -iname '*.rtf' -print0 \
	| while IFS= read -r -d '' f; do \
	    rel="$${f#$(IN_DIR)/}"; \
	    out="$(OUT_DIR)/$${rel%.rtf}.txt"; \
	    mkdir -p "$$(dirname "$$out")"; \
	    head_bytes="$$(head -c 4096 "$$f" | tr -d '\0' | tr '[:upper:]' '[:lower:]')"; \
	    if grep -q '\\ansicpg1251' <<< "$$head_bytes"; then \
	      pandoc "$$f" -f rtf --from-encoding=cp1251 -t plain -o "$$out"; \
	    else \
	      pandoc "$$f" -f rtf -t plain -o "$$out"; \
	    fi; \
	    echo "→ $$out"; \
	  done
	@echo "✅ Готово: $(OUT_DIR)"

clean_texts:
	@rm -rf "$(OUT_DIR)"
	@echo "🧹 Удалено: $(OUT_DIR)"
