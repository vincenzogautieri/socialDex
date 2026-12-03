# Changelog

## 2.0.0
- Django 5.2 LTS; new SQLite lab database; retain original migration history.
- Versioned salted title/body commitments, export and offline verification.
- Replace automatic signing/broadcast with explicit external anchoring and operator-only read-only finalized Sepolia verification.
- Remove IP collection and ineffective word blacklist; escaped search, authenticated paginated JSON, backend admin checks, POST logout and session CSRF.
- Responsive local CSS, private Codespaces setup, CI and bilingual docs.
- Formatted JSON proof export with automatic attachment download.
- Codespaces: 23 offline and 12 Django integration tests passed before the download change; manual download and independent verification, tamper rejection, search and restart persistence confirmed.
- Live Sepolia smoke test completed on 2026-12-03: external signing, successful inclusion, rejection before finality, acceptance after finality, cached evidence in the UI and downloaded JSON, independent offline integrity verification.
- Final automated rerun after the download change and CI status still pending; no independent production security audit.
