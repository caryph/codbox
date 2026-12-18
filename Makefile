# UltraBox - local dev helpers. Nothing here deploys or publishes.
# Full builds (synth+player+editor) go through npm run build / CI.

PORT ?= 8090
NPX  ?= npx
STAMP := .build-stamp

.DEFAULT_GOAL := help
.PHONY: help serve editor check clean stamp

help:
	@echo "make serve   - build editor bundle, then serve website/ on :$(PORT)"
	@echo "make editor  - build website/beepbox_editor[.min].js only"
	@echo "make check   - type-check editor, player, synth without emitting"
	@echo "make clean   - remove build/ and to_deploy/"

# Main test flow: rebuild, serve, open the URL printed.
serve: editor
	python3 ./tools/serve.py website $(PORT)

editor:
	bash ./compile_beepbox_editor.sh
	@touch $(STAMP)

check:
	$(NPX) tsc --noEmit -p tsconfig.json
	$(NPX) tsc --noEmit -p tsconfig_player.json
	$(NPX) tsc --noEmit -p tsconfig_synth_only.json

clean:
	rm -rf build to_deploy $(STAMP)
