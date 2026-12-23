# dlp-pre-commit

Pre-commit hooks for [Spidercob DLP](https://spidercob.com) — block commits that contain API keys, passwords, AWS credentials, and 40+ other secret and PII patterns.

**No signup required for the secrets-only or critical-only hooks.** They use `dlp-patterns` locally and do not send file contents over the network. The full PII + secrets hook requires a Spidercob account and uploads files to the Spidercob API.

## Setup

```bash
pip install pre-commit
pre-commit install
```

Add to `.pre-commit-config.yaml`, replacing `<revision>` with a release tag or commit SHA that contains the hook installation fix:

```yaml
repos:
  - repo: https://github.com/SpiderCob/dlp-pre-commit
    rev: <revision>
    hooks:
      - id: dlp-scan-secrets-only
```

## Available hooks

| Hook ID | What it scans | Account needed |
|---|---|---|
| `dlp-scan-secrets-only` | API keys, AWS credentials, tokens, passwords, DB strings, 40+ patterns; blocks HIGH and CRITICAL findings | No — fully offline |
| `dlp-scan-critical-only` | CRITICAL severity only — high-confidence keys and tokens | No — fully offline |
| `dlp-scan-full` | PII (SSN, CC, email, phone) + all secrets | Yes — requires `SPIDERCOB_TOKEN` |

## Examples

### Secrets only (recommended, zero config)

```yaml
repos:
  - repo: https://github.com/SpiderCob/dlp-pre-commit
    rev: <revision>
    hooks:
      - id: dlp-scan-secrets-only
```

### Full PII + secrets scan (requires token)

Set `SPIDERCOB_TOKEN` in the environment where you run Git or pre-commit. Do not put your token in `.pre-commit-config.yaml`.

```yaml
repos:
  - repo: https://github.com/SpiderCob/dlp-pre-commit
    rev: <revision>
    hooks:
      - id: dlp-scan-full
```

### Scan specific file types only

```yaml
repos:
  - repo: https://github.com/SpiderCob/dlp-pre-commit
    rev: <revision>
    hooks:
      - id: dlp-scan-secrets-only
        types: [python, javascript, yaml]
```

## What gets detected

**Secrets (offline, no account):**
- AWS access keys and secret keys
- GitHub / GitLab personal access tokens
- Stripe, Twilio, SendGrid API keys
- Private RSA/EC keys
- Database connection strings (Postgres, MySQL, MongoDB)
- JWT tokens
- Generic high-entropy strings likely to be secrets

**PII (requires Spidercob account):**
- Social Security Numbers
- Credit card numbers (PCI)
- Email addresses in sensitive context
- Phone numbers
- Passport / driver's license numbers

## Get a token

Sign up free at [spidercob.com](https://spidercob.com/register).
