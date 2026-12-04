# Contributing to transversa

Thank you for considering a contribution. Bug reports, documentation fixes,
new enumeration algorithms, recognition procedures and benchmarks are all
welcome.

## Ground rules

- Be respectful. All participation is covered by the
  [Code of Conduct](CODE_OF_CONDUCT.md).
- Every algorithm needs a reference, a stated guarantee (correctness,
  complexity or delay) and a randomized cross-check against brute force.
- Every recognition result needs a certificate and an independent verifier
  that does not reuse the recognition algorithm.
- Public functions and classes need NumPy style docstrings and type hints.

## Development setup

```bash
git clone https://github.com/yunusimanov/transversa.git
cd transversa
python -m venv .venv
source .venv/bin/activate        # On Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pre-commit install
```

## Running the checks

```bash
pytest                       # unit tests, doctests and brute-force cross-checks
pytest -m "not slow"         # skip the longer randomized cross-checks
ruff check .                 # lint
ruff format .                # format
mypy                         # static types (strict mode)
mkdocs serve                 # documentation preview
nox                          # everything, on all supported Python versions
```

## Pull requests

1. Open an issue first for larger changes so the design can be discussed.
2. Create a branch from `main`.
3. Add tests. Coverage should not decrease.
4. Add an entry under `Unreleased` in [CHANGELOG.md](CHANGELOG.md).
5. Make sure all checks pass, then open the pull request.

Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/),
for example `feat(enumeration): add the RS algorithm` or
`fix(recognition): handle graphs without edges`.

## Reporting bugs

Use the bug report template and include a minimal reproducible example, the
transversa version (`python -c "import transversa; print(transversa.__version__)"`)
and your Python and NetworkX versions.

## Security issues

Do not open public issues for security problems. See [SECURITY.md](SECURITY.md).

## License

By contributing you agree that your contributions are licensed under the
[Mozilla Public License 2.0](LICENSE).
