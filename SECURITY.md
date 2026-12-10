# Security Policy — CryptoDiversity

## Supported Versions

| Version | Supported |
|---------|-----------|
| 0.1.x   | ✅        |
| < 0.1   | ❌        |

## Reporting a Vulnerability

If you find a security vulnerability in CryptoDiversity, please
report it privately.

Do not open a public GitHub issue.

Contact: gitdeeper@gmail.com

Please include:
- A clear description
- Steps to reproduce
- Potential impact
- Suggested fix (if any)

## Scope

CryptoDiversity is a **research framework**, not a production
service. It does not:

- Handle real cryptographic keys.
- Perform actual encryption or key exchange.
- Store or transmit sensitive data.
- Provide authentication or authorization.

The tool analyzes **synthetic cryptographic configurations** and
computes structural metrics. It is not a security-critical
component in any operational system.

## What to report

- Code execution vulnerabilities (e.g., through malicious JSON
  configurations).
- Path traversal in file loading.
- Denial of service through malformed configurations.

## What NOT to report

- Claims about the security of any specific PQC algorithm.
- "This tool doesn't encrypt data" — by design.
- Concerns about the mathematical taxonomy — these are research
  choices, not vulnerabilities.

## Response

We aim to respond within 7 days. Confirmed vulnerabilities will be
patched and disclosed after a fix is available.

---

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance
