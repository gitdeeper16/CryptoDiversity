# CryptoDiversity Installation

**CryptoDiversity: Cryptographic Assumption Concentration and Dependency Risk Analysis**

Version: 0.1.0
Repository: github.com/gitdeeper16/CryptoDiversity

---

## System Requirements

- Python: 3.10 or newer
- OS: Linux, macOS, or Windows (WSL2)
- RAM: 500 MB
- Storage: 20 MB

---

## Installation from source

```bash
git clone https://github.com/gitdeeper16/CryptoDiversity.git
cd CryptoDiversity
pip install -e .
```

---

Development installation

```bash
pip install -e ".[dev]"
```

Includes pytest, pytest-cov, black, ruff.

---

Verify installation

```bash
PYTHONPATH=src pytest tests/ -q
# 128 passed
```

---

Running the tool

```bash
cryptodiversity --version
cryptodiversity validate tests/fixtures/configs/C6.json
cryptodiversity analyze tests/fixtures/configs/C6.json
```

---

Troubleshooting

ModuleNotFoundError: cryptodiversity
→ Ensure you ran pip install -e . or set PYTHONPATH=src.

pytest: command not found
→ Install dev dependencies: pip install -e ".[dev]".

---

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance
