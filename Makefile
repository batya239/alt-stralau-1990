# Run "make" to see the commands.
# Wrangler is Cloudflare's deployment tool; npx downloads it when it is first needed.
WRANGLER = npx --yes wrangler@4.175.0
NAME ?= alt-stralau-1990

.PHONY: help dev build preview deploy

help:
	@echo "make dev      run the scene on this computer while editing"
	@echo "make build    build the site into web/dist"
	@echo "make preview  build, then serve it here the way Cloudflare will"
	@echo "make deploy   build and publish to Cloudflare (first time: opens a login page)"
	@echo "              another address: make deploy NAME=my-name"

web/node_modules/.package-lock.json: web/package-lock.json web/package.json
	cd web && npm ci --no-audit --no-fund
	@touch $@

dev: web/node_modules/.package-lock.json
	cd web && npm run dev

build: web/node_modules/.package-lock.json
	cd web && npm run build

preview: build
	$(WRANGLER) dev

deploy: build
	$(WRANGLER) deploy --name $(NAME)
