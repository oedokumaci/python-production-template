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

Then install Copier:

```bash
uvx copier --with copier-templates-extensions
```

Then you can clone the repository, enter it and set it up with:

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

Run `make setup` and `make test` from the repository root. Generation tests create a temporary local Git remote and exercise the generated project's quality, documentation and test tasks. They require no GitHub write credentials.

To check a commit already pushed to `oedokumaci-testing` on `main`, run `make wait-ci COMMIT=<full-commit-sha>`. The same read-only check is available from the CI workflow's manual dispatch. It waits up to 20 minutes for that commit's push run.

Edit `requirements.in` when changing the generator's tools, then refresh the hash-locked installation file with `uv pip compile --python-version 3.13 --universal --generate-hashes --no-emit-index-url --no-annotate --no-header requirements.in -o requirements.txt`. Generated projects create `uv.lock` during setup. Commit it with `pyproject.toml` so CI uses the same resolved versions.
