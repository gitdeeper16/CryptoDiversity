# CryptoDiversity Deployment Guide

**CryptoDiversity: Cryptographic Assumption Concentration and Dependency Risk Analysis**

Version: 0.1.0
Repository: github.com/gitdeeper16/CryptoDiversity
DOI: 10.5281/zenodo.25034665

---

## Overview

CryptoDiversity is a **research framework**, not a production service.
It does not run a server, expose an API, or accept user traffic. It is
a Python package that measures cryptographic assumption concentration
and implementation dependency.

The deployment guide describes how to install, run, and verify the
framework.

---

## Installation

```bash
git clone https://github.com/gitdeeper16/CryptoDiversity.git
cd CryptoDiversity
pip install -e .
```

Requires Python 3.10+.

---

Verification

```bash
PYTHONPATH=src pytest tests/ -q
# 128 passed
```

---

Running the experiments

```bash
PYTHONPATH=src python3 scripts/run_d001_baseline.py
PYTHONPATH=src python3 scripts/run_d002_resilience.py
PYTHONPATH=src python3 scripts/run_d003_type_b.py
```

Output: reports/.

---

Usage

```bash
cryptodiversity validate tests/fixtures/configs/C6.json
cryptodiversity analyze tests/fixtures/configs/C6.json --pretty
cryptodiversity analyze-dir tests/fixtures/configs/ --out-dir reports/
```

---

What this deployment is NOT

· A production-ready cryptographic inventory tool.
· A real-time system.
· A network service.
· A multi-tenant application.

It is a research framework for measuring cryptographic diversity.

---

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance
