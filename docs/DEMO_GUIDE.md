# QueueLess local synthetic demonstration

This is a **loopback-only fictional demonstration**, not a public deployment or
real-time queue feed. It needs Linux x86-64 Docker, Compose, and the eight
trusted frozen serving files. Never download or deserialize an untrusted model
bundle. The tracked `configs/deployment/serving_artifacts_v1.json` supplies
the trusted file hashes; an archive hash alone is not an authenticity proof.

## Provision trusted serving files

When the eight original approved files are present under `artifacts/ml/`, create
and verify the ignored, deterministic local archive:

```powershell
& .\.venv\Scripts\python.exe tools\release_bundle.py create
& .\.venv\Scripts\python.exe tools\release_bundle.py verify
```

For a **fresh checkout**, transfer this archive through a separately trusted
offline channel, verify its SHA-256 against the locally recorded release receipt,
then stage it from that checkout's root:

```powershell
Get-FileHash C:\trusted\queueless-serving-v1.zip -Algorithm SHA256
& .\.venv\Scripts\python.exe tools\release_bundle.py provision --archive C:\trusted\queueless-serving-v1.zip --destination artifacts\deployment\phase6a_v1
& .\.venv\Scripts\python.exe tools\provision_deployment_artifacts.py verify
```

For the Phase 6C local bundle, the recorded archive SHA-256 is
`9bf6f07cf0ab74c4a1c48d5cc6ebaeec043d6744dc7197f8e2083d8fdec7313b`
and its size is 130,658 bytes. Confirm both before staging. A future release
needs its own independently trusted receipt.

The command refuses an existing destination, unexpected or unsafe ZIP paths,
duplicate entries, corrupted pinned bytes, or altered metadata. It does not
deserialize joblib. Its manifest is read from tracked source, not from the ZIP.
The archive and staged models stay ignored by Git and outside Docker build
contexts. No public artifact distribution channel exists yet.

## Start the public demo profile locally

From the repository root, with the verified staged bundle:

```powershell
docker compose -f compose.yaml -f compose.demo.yaml config --quiet
docker compose -f compose.yaml -f compose.demo.yaml build
docker compose -f compose.yaml -f compose.demo.yaml run --rm --no-deps backend python -m queueless.storage --database /var/lib/queueless/queueless.sqlite3 init
docker compose -f compose.yaml -f compose.demo.yaml run --rm --no-deps backend python -m queueless.storage --database /var/lib/queueless/queueless.sqlite3 seed-demo
docker compose -f compose.yaml -f compose.demo.yaml up -d --no-build
curl.exe --noproxy '*' http://127.0.0.1:8080/api/v1/health
curl.exe --noproxy '*' http://127.0.0.1:8080/api/v1/ready
```

Open `http://127.0.0.1:8080/`. The original two-snapshot fixed demo remains
at `demo_canteen`. **Optionally** add a separate 20-snapshot fictional history:

```powershell
docker compose -f compose.yaml -f compose.demo.yaml run --rm --no-deps backend python -m queueless.storage --database /var/lib/queueless/queueless.sqlite3 seed-demo-history
```

It creates `demo_history_canteen` with deterministic January 2026 UTC aggregate
snapshots, varying queue/counter counts, partial and unavailable measurements,
and explicit synthetic provenance. It is neither the frozen research dataset
nor real operational data. Repeating either seed command fails on duplicate
IDs; it never silently overwrites records. The public profile has no operator
token. Analytics and ingestion return 403. The frontend binds only
`127.0.0.1:8080`; the backend has no host port and is attached only to an
internal Docker network. Both containers run non-root with read-only root
filesystems, and the model mount is read-only.

To restart, use `docker compose -f compose.yaml -f compose.demo.yaml restart`.
To stop while retaining SQLite data, use:

```powershell
docker compose -f compose.yaml -f compose.demo.yaml down
```

Do not use `down -v` unless you intentionally want to delete the named
database volume. Initialization and seeding are never done at normal startup.

## Separate authorized local operator view

The operator override uses a different Compose project and SQLite volume. Set
a test-only token in the current shell without printing it:

```powershell
$env:QUEUELESS_LOCAL_OPERATOR_TOKEN = (& .\.venv\Scripts\python.exe -c 'import secrets; print(secrets.token_hex(32))')
$env:QUEUELESS_E2E_OPERATOR_TOKEN = $env:QUEUELESS_LOCAL_OPERATOR_TOKEN
docker compose -f compose.yaml -f compose.operator.yaml build
docker compose -f compose.yaml -f compose.operator.yaml run --rm --no-deps backend python -m queueless.storage --database /var/lib/queueless/queueless.sqlite3 init
docker compose -f compose.yaml -f compose.operator.yaml run --rm --no-deps backend python -m queueless.storage --database /var/lib/queueless/queueless.sqlite3 seed-demo
docker compose -f compose.yaml -f compose.operator.yaml run --rm --no-deps backend python -m queueless.storage --database /var/lib/queueless/queueless.sqlite3 seed-demo-history
docker compose -f compose.yaml -f compose.operator.yaml up -d --no-build
```

Only run this local profile on a trusted machine. A shared token is not
production per-user identity; the token is visible to local Docker
administrators via container configuration. Never run public and operator
profiles on the same port at once. Stop and clear the current shell:

```powershell
docker compose -f compose.yaml -f compose.operator.yaml down
Remove-Item Env:QUEUELESS_LOCAL_OPERATOR_TOKEN
Remove-Item Env:QUEUELESS_E2E_OPERATOR_TOKEN
```

## Known deployment limits

Synthetic snapshots are historical, not live. A restricted Y15 model estimate
is not an unrestricted wait. The serving guard can withhold independently
trained service probabilities; it does not establish accuracy for those left
available. Intervals have conditional undercoverage. There is no TLS edge,
per-user identity/audit, distributed rate limiting, backup/retention policy,
trusted public artifact channel, or real-world validation. Do not expose this
Compose profile to the internet.
