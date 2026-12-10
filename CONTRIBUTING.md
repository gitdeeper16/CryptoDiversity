# Contributing to CryptoDiversity

**CryptoDiversity: Cryptographic Assumption Concentration and Dependency Risk Analysis**

---

## Code of Conduct

By participating, you agree to abide by our [Code of Conduct](CODE_OF_CONDUCT.md).

---

## Getting Started

1. Fork the repository:
   ```bash
   git clone https://github.com/gitdeeper16/CryptoDiversity.git
   cd CryptoDiversity
```

2. Install in development mode:
   ```bash
   pip install -e ".[dev]"
   ```
3. Run the test suite:
   ```bash
   PYTHONPATH=src pytest tests/ -q
   ```

---

How to contribute

Reporting bugs

Open an issue at:
https://github.com/gitdeeper16/CryptoDiversity/issues

Include:

· Python version
· Steps to reproduce
· Expected vs. actual behavior
· The configuration JSON (if applicable)

Suggesting features

Open an issue with the enhancement label.

Pull requests

1. Create a feature branch from main.
2. Add tests for new functionality.
3. Ensure PYTHONPATH=src pytest tests/ -q passes.
4. Update CHANGELOG.md under [Unreleased].
5. Submit a PR with a clear description.

---

Development setup

```bash
git clone https://github.com/gitdeeper16/CryptoDiversity.git
cd CryptoDiversity
pip install -e ".[dev]"
```

Running the experiments

```bash
PYTHONPATH=src python3 scripts/run_d001_baseline.py
PYTHONPATH=src python3 scripts/run_d002_resilience.py
PYTHONPATH=src python3 scripts/run_d003_type_b.py
```

Running the tests

```bash
PYTHONPATH=src pytest tests/ -v
```

Code style

· Black (line-length 100).
· Ruff for linting.
· Type hints where practical.

---

License

By contributing, you agree that your contributions will be licensed under
MIT (code) and CC BY 4.0 (documentation).

---

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance
