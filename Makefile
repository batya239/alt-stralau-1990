# Run "make" to see the commands.
# Wrangler is Cloudflare's deployment tool; npx downloads it when it is first needed.
WRANGLER = npx --yes wrangler@4.175.0
BASE = /alt-stralau-1990/

.PHONY: help dev build preview deploy

help:
	@echo "make dev      run the scene on this computer while editing"
	@echo "make build    build the site into web/dist"
	@echo "make preview  build, then serve it here the way Cloudflare will"
	@echo "make deploy   build and publish to batya239.io$(BASE) (first time: opens a login page)"

web/node_modules/.package-lock.json: web/package-lock.json web/package.json
	cd web && npm ci --no-audit --no-fund
	@touch $@

dev: web/node_modules/.package-lock.json
	cd web && npm run dev

build: web/node_modules/.package-lock.json
	cd web && npm run build -- --base $(BASE)

preview: build
	$(WRANGLER) dev

# stops if the contact details for the Impressum are missing
deploy: export NEED_IMPRINT = 1
deploy: build
	$(WRANGLER) deploy
