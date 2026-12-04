# Installation

transversa requires Python 3.10 or newer.

## From PyPI

```bash
pip install transversa
```

The core has no runtime dependencies. NetworkX is optional:

```bash
pip install "transversa[networkx]"
```

Every graph function also accepts a plain dictionary that maps each vertex
to its neighbours, so NetworkX is only needed for the conversion helpers in
`transversa.convert` and for your own graph construction.

## From source

```bash
git clone https://github.com/yunusimanov/transversa.git
cd transversa
pip install -e ".[dev]"
```

| Extra | Contents |
| --- | --- |
| `networkx` | NetworkX |
| `test` | pytest, pytest-cov and NetworkX |
| `lint` | ruff and mypy |
| `docs` | MkDocs, Material theme and mkdocstrings |
| `dev` | all of the above plus nox and pre-commit |

## Checking the installation

```bash
python -c "import transversa; print(transversa.__version__)"
transversa --version
```
