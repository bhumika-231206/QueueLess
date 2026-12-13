# Future cafeteria observation collection

No real observations have been collected or invented. `templates/real_observations.csv`
contains only the exact observation-schema header. Store future records under ignored
`data/real/`; never commit them.

Before collection, obtain campus/operator permission, define allowed locations and
times, a retention/deletion schedule, access controls and any institutional ethics
review. Record a nonpersonal permission reference, not a person's name or contact.
Anonymous IDs identify events or sessions, never people, devices or cross-visit identities.
Precise timestamps can still allow linkage; assess risk and publish only approved
aggregates. Software does not certify consent or automatically detect PII in text.

Use `queueless.data.ingestion.ingest_real_csv(path, session=..., location=...,
created_at=...)`. Supply an existing QueueLocationConfig and a CollectionSession with
session_id, location_id, UTC start/end, timestamp_precision_seconds, procedure_version
and permission_reference. The returned IngestedSession preserves session metadata,
validated observations and REAL provenance. The adapter rejects synthetic rows,
invalid references, duplicates and observations outside the session window. An empty
template is valid and produces zero observations.

Train observers on arrival, service-start/end and observation-end definitions. Record
queue counts and operational/busy counters only when actually measured. Synchronize
clocks and document clock error, rounding and missed events. Use UTC six-digit
fractional text for interchange; padding zeros does not imply microsecond measurement
precision. Record actual precision separately. No phone, image, name, face, device ID,
free-text customer description or persistent person identifier is required.

Use `real` source_type; leave scenario_id and run_id empty. Unknown optional counts
stay empty. A waiting outcome requires confirmed presence through observation_end_time;
an unknown outcome means follow-up is missing. In-service observations have known
waiting time even without service_end_time. Abandoned requires the observed departure
timestamp and must not become a completed wait target. Do not guess missing times.

Future chronological evaluation must hold complete sessions/related observation
windows together, train on earlier sessions and test on later days, with a suitable
gap for overlapping history. Keep multiple observers' records of the same event in
one group and resolve duplicates explicitly before inclusion. Document availability
latency, collection coverage, changed staffing and missingness. No chronological split
adapter or real-world accuracy experiment is implemented in Phase 1C.
