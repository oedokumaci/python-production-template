# Contributing

Contributions are welcome, and they are greatly appreciated!
Every little bit helps, and credit will always be given.

## Environment setup

You only need two tools, [uv](https://github.com/astral-sh/uv)
and [Copier](https://github.com/copier-org/copier).

=== "Linux/macOS"

    ```bash
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

=== "Windows"

    ```powershell
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
    ```

Clone the repository and install its hash-locked generator tools:

```bash
git clone https://github.com/oedokumaci/python-production-template
cd python-production-template
make setup
```

## Running tests

To run the tests, use:

```bash
make test
```

## Serving docs

To serve the docs locally, use:

```bash
make docs
```

## Testing the generator

Run `make setup` and `make test` from the repository root. Use `make typecheck` to check the generator extensions and test helpers directly. The generated project checks annotations and types in both `src/` and `tests/` as part of its CI task. Generation tests create a temporary local Git remote and exercise the generated project's quality, documentation and test tasks. They require no GitHub write credentials.

To check a commit already pushed to `oedokumaci-testing` on `main`, run `make wait-ci COMMIT=<full-commit-sha>`. The same read-only check is available from the CI workflow's manual dispatch. It waits up to 20 minutes for that commit's push run.

## Updating generator dependencies

Edit `requirements.in`, run `make lock-tools`, then commit the updated hash-locked `requirements.txt`. `uv.toml` applies a 30-day cooldown to registry uploads during resolution. `make setup` installs the recorded versions and verifies their hashes. To update an existing tool, add `--upgrade-package NAME` to the compile command shown by `make -n lock-tools`.

For an urgent advisory, set a minimum fixed version in `requirements.in`. Add just that package to `[exclude-newer-package]` in `uv.toml`, using a UTC timestamp immediately after the reviewed release artifacts were uploaded. Record the advisory and the date the release clears 30 days. Recompile, inspect the lock and run `make test`. Remove the exception after that date so future versions can resolve normally. The existing semver entry is an example of a bounded exception.
