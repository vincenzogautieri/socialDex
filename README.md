# SocialDex — Content Integrity Lab (v2.0.0)

[![SocialDex integrity tests](https://github.com/vincenzogautieri/socialDex/actions/workflows/test.yml/badge.svg)](https://github.com/vincenzogautieri/socialDex/actions/workflows/test.yml)

[Italiano](README.it.md)

Educational multi-user Django content feed with verifiable SHA-256 commitments and optional read-only Ethereum Sepolia evidence verification. A local digest is **not** a trusted timestamp, signature, proof of authorship, or legal certification. The app does not send transactions, manage wallets or require a paid service. All signed-in users can read posts; use synthetic data only.

## Features and architecture
- Registration, login, POST logout, session-based CSRF tokens, local stylesheet, server-side authorization for admin statistics.
- `API/proof.py`: versioned commitment over title, body and random 256-bit nonce; deterministic verification of the same serialized values. JSON array `["socialdex-content-v2", title, content, nonce]`, UTF-8, no extra whitespace, no ASCII escaping; SHA-256 lowercase hex. Exact Unicode strings, no normalization in the proof function. Django form submission strips leading/trailing whitespace. Nonce is disclosed in exports; not encryption.
- `API/views.py`: authenticated feed, search (case-insensitive substring, not full-text index), user statistics and paginated JSON (25 posts/page). Local post creation does not contact a network. No edit route; Django admin cannot add or edit posts. A privileged database operator can still alter/delete data. An independently retained proof is needed to detect replacement of both content and hash.
- `API/utils.py`: optional RPC verification of exact 32-byte digest payload on Sepolia, receipt status, zero value, null recipient, canonical block and finalized height. Requires a trusted HTTPS RPC server; not a light client or consensus proof. Evidence cached with checked time and digest. `verify_anchor` is an operator-only management command, never exposed as a web endpoint. No signing or broadcast provided.
- `verify_proof.py`: independent offline verification of a JSON export. Verifies title/body only, not author, local time, anchor or database metadata.

## Quick offline verification (no dependencies)
```bash
python -m unittest API.test_proof -v
python demo.py
python verify_proof.py proof-export-demo.json
```

## Run in private GitHub Codespaces
```bash
python -m pip install -r requirements.txt
python setup_demo.py
export DJANGO_DEBUG=True
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate --noinput
python manage.py test API.tests accounts.tests -v 2
python manage.py runserver 0.0.0.0:8000
```
Open forwarded port 8000, **Private**. Register a fictitious account. Publish a synthetic title/body; open its proof details and click **Export proof JSON** to download a formatted `proof-export-<id>.json` file. Upload the downloaded file from your computer to the Codespace before verifying it with `python verify_proof.py proof-export-<id>.json` (replace `<id>` with the post ID). Check the `Local proof only` state and test the verifier with the exported file, then alter a copy of the title or body and verify again (exit code 1). Search, sign out, register a second user and confirm the feed and proof survive restart. Local browser: http://127.0.0.1:8000 with the development server. `setup_demo.py` preserves an existing `.env`; keep the secret private. Never publish the development server. Codespaces-specific origins are restricted to debug + the current forwarded host and localhost:8000; CSRF remains enabled. Do not resubmit stale forms after login/logout; reload a fresh page. Registration and publishing were manually verified in a private Codespaces browser session; other browser/proxy combinations are not exhaustively tested.

## Optional Sepolia evidence (not required for the demo)
This version deliberately replaces automatic wallet-based transaction submission with external signing and read-only verification. For a live test, use a separate dedicated **testnet-only** signer outside the app. If you already have a funded Sepolia test wallet, submit a zero-value transaction to `0x0000000000000000000000000000000000000000` with exactly `0x` plus the 64 hex characters of the post digest as the transaction data (raw bytes, not ASCII hex text). Do not send funds or personal data, and do not use mainnet. Gas is required on the testnet. Do not store private keys in the lab. Wait for finalization and then set `SEPOLIA_RPC_URL` in the private `.env` to a trusted HTTPS Sepolia RPC endpoint and run:
```bash
python manage.py verify_anchor POST_ID 0xTRANSACTION_HASH
```
Replace placeholders with the actual numeric post ID and 66-character transaction hash. The command rejects the wrong chain, pending/reverted/unfinalized transactions, mismatches and invalid RPC responses. No automatic retry or polling. A successful response saves cached evidence; run the command again for re-verification. It does not establish who authored the post, and the block timestamp is not a legally qualified timestamp. Automated tests use simulated RPC responses. A separate live Sepolia smoke test passed on 2026-12-03 (see below). External signing was performed in a separate Python environment with `eth-account==0.14.0`, using an encrypted test wallet outside the repository and a public HTTPS RPC endpoint. The app itself remains read-only.

## Upgrade and safety
Back up the original repo and any legacy data outside Git. New database `socialdex-v2.sqlite3` is intentionally separate; no automatic import of legacy data. The supplied original migrations are retained with additive proof fields and removal of the legacy IP profile. Do not apply these changes to your original database without a separate migration review. Old content-only hashes/transaction IDs do not satisfy the v2 protocol. No IP monitoring, private keys, word blacklist (not real moderation), public API, live signing, account rate limiting, production deployment, or independent security audit. For a lab reset back up and remove only the v2 database with the server stopped. Never commit `.env`, databases, proof exports with real content or secrets. Check Git history for old credentials and revoke exposed keys.

## Verification status
Python 3.13.5 in the review environment: 23 offline unit tests passed, including mocked Sepolia success/failures; demo, CLI and Python source compilation passed. On 2026-12-03 the maintainer reported 23/23 offline tests (0.003 s), successful demo and CLI verification, Django 5.2.20 installation, clean `pip check`, system check, no pending model changes, successful migrations and 12/12 Django integration tests (4.669 s) in GitHub Codespaces. Browser checks confirmed registration/login, offline publishing, local integrity, automatic JSON download, independent verification of the downloaded proof, rejection of a modified copy, search and persistence after restart. The 35 automated tests were passed before the download change; the final rerun and GitHub Actions matrix (Python 3.12/3.14) must be checked before release. A live Sepolia test was also completed successfully (see below). AI-assisted redevelopment for learning and portfolio purposes; review and understand code before use.

## Live Sepolia smoke test — 2026-12-03
The maintainer's Codespaces logs, browser screenshots and downloaded JSON record a successful test of one synthetic post, `Purchase Order 001`. A dedicated encrypted test wallet was funded with faucet tokens; a separate signer submitted the exact digest as raw bytes in a zero-value transaction. SocialDex rejected the transaction before finalization and accepted it afterwards. The feed and detail view displayed `Sepolia verified (cached)`, and the exported JSON included the cached evidence while independent offline integrity verification still passed.

- Network: Sepolia (11155111); block: 12263843; block timestamp: 2026-12-03 15:28:48 UTC.
- Transaction: [0x3bf944773ef561c76880027635ee908a31a85e16419b0f8c682e7a4efbc9f222](https://sepolia.etherscan.io/tx/0x3bf944773ef561c76880027635ee908a31a85e16419b0f8c682e7a4efbc9f222).
- Checked at: 2026-12-03 15:48:00 UTC.
- RPC provider used: PublicNode (`https://ethereum-sepolia-rpc.publicnode.com`); free testnet tokens, zero real funds used.

This documents one successful live test, not exhaustive validation across providers or production readiness. Evidence depends on the configured trusted RPC; the exported anchor is not independently validated by `verify_proof.py`. No legal certification or qualified timestamp is implied.
