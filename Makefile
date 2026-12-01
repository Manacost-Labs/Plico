.PHONY: check lint test

check: lint test

lint:
	@for f in $$(git ls-files '*.php'); do php -l "$$f" >/dev/null || exit 1; done
	@for f in $$(git ls-files '*.sh'); do bash -n "$$f" || exit 1; done
	@echo "lint: PHP and shell syntax OK"

test:
	@python3 -B -m unittest discover -s tests -p 'test_*.py'
	@python3 -B ops/nginx/media-negotiation/test_deploy.py
	@python3 -B ops/nginx/media-negotiation/test_tls.py
