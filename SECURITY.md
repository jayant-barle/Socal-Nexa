# Security Policy — Social Nexa (Stage 01)

## 1. Secret Management

- Never store API keys, access tokens, passwords, or private keys in `config/settings.json` or any tracked file.
- `ConfigManager` actively rejects and ignores keys containing secret markers (`token`, `password`, `secret`, `api_key`, `apikey`, `credential`, `private_key`).
- `.env` files, `*.pem`, `*.key`, `config/*`, `data/*`, `logs/*`, and `backups/*` are excluded in `.gitignore`.
- Use `.env.example` only as a template with non-sensitive placeholder values.

## 2. Logging Restrictions

- `app/logging/logger.py` attaches a `RedactingFilter` to both console and rotating file handlers to mask common secret patterns (`token=...`, `password=...`, `api_key:...`, `bearer ...`) with `[REDACTED]`.
- Never pass raw credentials, session cookies, or authorization headers into log statements.

## 3. Configuration & Path Safety

- Configuration parsing handles malformed JSON gracefully and falls back to safe defaults without crashing.
- Path resolution uses `pathlib.Path` anchored to the application root rather than trusting the current working directory.
