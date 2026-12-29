# Security Policy

## Supported Versions

| Version | Supported |
| --- | --- |
| `1.0.x` (main) | Yes |
| `< 1.0` | No |

## Threat Model & Architectural Invariants

`meihua-yishu` distinguishes between two security/integrity boundaries:

1. **Deterministic Computation Integrity**
   - Hexagram calculations (`engine.py`), chronology normalization (`calendar.py`), and rule-based assessments (`rules.py`) must remain deterministic, pure, and free of LLM mutation.
   - AI narrator outputs are checked by `verify_narrator_output()`, which restores ground-truth `facts` and `rule_trace` if drift or prompt injection alters them.
2. **Self-Hosted Web & API Security**
   - When `DJANGO_DEBUG=false`, `config/settings.py` refuses to boot with the default development `DJANGO_SECRET_KEY` (`ImproperlyConfigured`).
   - Do **not** expose unauthenticated endpoints directly to the public internet without configuring `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`, HTTPS termination (`Caddy` / reverse proxy / Cloudflare Tunnel), and API key ownership scoping where needed.
   - Never commit `.env`, `db.sqlite3`, API keys, or private network addresses.

## Reporting a Vulnerability

If you discover a security vulnerability (such as authentication bypass, secret leakage, unsafe deserialization, or XSS/injection in the Django workbench):

1. **Do not** open a public GitHub issue with exploit details.
2. Please report privately via **GitHub Security Advisories** (`Security` tab -> `Report a vulnerability`) or email `endfew@gmail.com` with:
   - Affected component/version
   - Reproduction steps or proof-of-concept
   - Impact assessment and suggested remediation (if available)

We aim to acknowledge reports within 72 hours and coordinate a fix before public disclosure.
