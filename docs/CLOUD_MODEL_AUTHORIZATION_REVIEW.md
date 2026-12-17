# Cloud Model Authorization Review

**Status: not authorized for cloud transfer or deployment.** This review records repository evidence; it does not grant rights or make owner decisions.

## Findings

### Model origin and ownership

The serving manifest identifies three prediction models: standalone XGBoost (xgboost.joblib, with a native XGBoost JSON representation), interval-associated point model (interval.joblib), and coherent survival model (survival.joblib). Their tracked receipts bind exact SHA-256 identities. Phase 3B/3C metadata, training protocols and reports identify QueueLess training runs and the synthetic research_v1 source; no external pretrained weights or real-world observations are identified in those records.

This supports project origin and synthetic provenance, but does not itself prove legal ownership of every serialized component or grant permission to transfer it to a cloud provider. The source MIT authorization does not expressly resolve model weights, serialized estimator contents, contributions by others, or third-party model distribution terms. **Owner decision required:** confirm ownership/authority to run and privately transfer these exact artifacts to Render, including any rights from contributors and applicable third-party terms.

### Training-data provenance

The model documentation traces training to QueueLess-generated synthetic QueueSim observations. Dataset cards state the data are synthetic and not measured cafeteria behavior. The full research dataset is not required by the deployment image or runtime bundle and must not be transferred. No protected test outcomes were accessed for this review.

### Dependency and image notices

docs/LICENSE_REVIEW.md inventories direct Windows Python packages and selected direct frontend packages, while explicitly warning that the transitive/native notice bundle is incomplete. The cloud Linux lock pins 27 Python wheel distributions, including xgboost-cpu; the frontend lock has 212 package license fields. Neither lock is a substitute for a complete attribution/notices bundle.

The Render image is multi-stage: digest-pinned node:26-alpine builds the frontend; digest-pinned python:3.12-slim-bookworm builds and runs the backend. Runtime includes the Python environment and compiled frontend, but not Node. Native/runtime components include Alpine and Debian base packages, Python wheels and native libraries brought by NumPy, SciPy/scikit-learn dependencies, and CPU XGBoost. Exact image SBOM and bundled license texts were not available in this read-only review; Docker was unavailable for inspecting the built image. Existing docs say native and base-image notices need separate review. **Unresolved:** generate and review a per-image SBOM/notices inventory, including transitive npm packages, wheel metadata, bundled native libraries, and base-image packages, before distributing the image.

### Rights by activity

| Activity | Current evidence and decision |
| --- | --- |
| QueueLess source distribution | Owner authorized MIT for source/documentation, subject to third-party notices. This is separate from models and datasets. |
| Private model runtime transfer to Render | No transfer authorization established. Requires owner confirmation for the exact bundle, provider/runtime purpose, access controls, retention/deletion, and applicable third-party terms. |
| Public model redistribution | Not authorized. Requires a separate explicit owner decision and complete model/dependency notices and redistribution-rights review. |
| Dataset distribution | Not authorized or needed. Synthetic provenance does not imply a distribution license; keep frozen dataset private and outside deployment. |

No additional third-party model attribution is evident in the tracked model card/serving receipts, but absence of a notice is not proof that none is required. Do not infer model rights from the QueueLess MIT LICENSE.

## Trusted secret-file provisioning procedure

The implemented cloud bootstrap expects a strict base64 file at /etc/secrets/serving.b64. It checks the archive SHA-256 against the tracked release identity, bounds encoded/decoded sizes, verifies the ZIP member set and each model file against the trusted serving manifest, verifies the frozen protocol, rejects unsafe paths/files, and only then permits trusted model loading. It fails closed for missing or corrupt input and does not fetch artifacts from a user-controlled URL.

After the owner has made the separate transfer decision, an authorized operator should obtain the release bundle from a trusted private source, independently verify the publisher/channel and recorded archive SHA-256, base64-encode without whitespace into a protected local file, and use the host's secret-file facility to mount it at the documented path. Restrict access to the owner/operator; do not put the content in Git, ordinary environment variables, build args, logs, CI caches, or public release assets. Confirm the provider's secret-file access, retention, backup and deletion behavior before provisioning. Rotate by replacing the mounted file only through a controlled deployment procedure; do not leave temporary copies behind. Hash verification authenticates bytes against a known digest, not the identity of the party who supplied that digest.

## Owner decisions required before deployment

1. Confirm authority for private transfer and cloud execution of the exact three model artifacts and associated metadata.
2. Confirm the serialized artifacts contain no third-party or contributor material whose terms prohibit this use.
3. Approve Render as recipient/operator and review its access, retention, backup and deletion terms for the secret file.
4. Decide separately whether public model redistribution is permitted; current status is no approval.
5. Complete image-specific SBOM and notices review and include required notices for any image distribution.
6. Keep dataset redistribution unapproved and excluded.

Until these decisions and notice review are complete, **NO-GO for model provisioning, external transfer, or cloud deployment**.
