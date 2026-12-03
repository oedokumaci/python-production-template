.PHONY: $(MAKECMDGOALS)

changelog:
	@.venv/bin/git-changelog -Tio CHANGELOG.md -Bauto -c angular -n pep440

clean:
	@rm -rf tests/tmp

cleantests:
	@rm -rf tests/tmp/.git
	@rm -rf tests/tmp/empty
	@rm -rf tests/tmp/CHANGELOG.md

docs:
	@.venv/bin/zensical serve

docs-deploy:
	@.venv/bin/zensical build --clean && .venv/bin/ghp-import -pfno site

format:
	@.venv/bin/ruff format .

gen generate:
	@bash -c 'source tests/helpers.sh && generate ${PWD} tests/tmp'

release:
	@test -n "$(version)" || { echo "error: usage: make release version=x.y.z" >&2; exit 1; }
	@git add CHANGELOG.md
	@git commit -m "docs: Update changelog for version $(version)"
	@git tag -m "" -a $(version)
	@git push
	@git push --tags

lock-tools:
	@uv pip compile --python-version 3.13 --universal --generate-hashes --no-emit-index-url --no-annotate --no-header requirements.in -o requirements.txt

setup:
	@uv venv --python 3.13 --allow-existing
	@uv pip sync --require-hashes requirements.txt

typecheck:
	@.venv/bin/ruff check --select ANN --ignore ANN401 extensions.py tests/*.py
	@.venv/bin/ty check --python .venv --error-on-warning extensions.py tests/*.py

test: typecheck
	@bash tests/test_filenames.sh
	@PATH="$(CURDIR)/.venv/bin:$$PATH" bash tests/test_project.sh
	@.venv/bin/python -m unittest discover -s tests -p 'test_*.py'

wait-ci: export TESTING_COMMIT = $(value COMMIT)
wait-ci:
	@python3 tests/wait_ci.py "$$TESTING_COMMIT"

DUTIES = \
	test-changelog \
	test-check \
	test-check-api \
	test-check-docs \
	test-check-quality \
	test-check-types \
	test-clean \
	test-coverage \
	test-docs \
	test-docs-deploy \
	test-format \
	test-help \
	test-lock \
	test-release \
	test-setup \
	test-test

$(DUTIES):
	@cd tests/tmp && make $(subst test-,,$@)
