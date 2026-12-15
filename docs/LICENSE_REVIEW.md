# License and attribution

Bhumika Gupta confirmed ownership or sufficient rights to license QueueLess
source contributions. The approved [MIT LICENSE](../LICENSE) uses
`Copyright (c) 2026 Bhumika Gupta`; Python and frontend package metadata
declare MIT. The license applies to original QueueLess source code and written
project documentation. It does not replace third-party licenses. The six
selected application screenshots were approved for display in this repository;
no separate reuse license for those images is granted here. Frozen model
binaries, the ignored research dataset, and any future real observations are
outside this source-code grant. Their distribution requires a separate rights
decision. This scope statement does not amend the standard MIT text.

Versions below were read from the installed Windows Python environment and
the frontend lock on 2026-12-15. Package metadata is a starting inventory,
not a complete legal review of transitive packages or bundled native libraries.

## Direct Python and build dependencies

| Direct package (installed version) | Reported license family |
| --- | --- |
| NumPy 2.5.5 | BSD-3-Clause with additional bundled 0BSD/MIT/Zlib/CC0 notices |
| SimPy 4.1.2 | MIT |
| Pandas 2.3.3; SciPy 1.18.1; scikit-learn 1.10.0; joblib 1.6.0 | BSD family |
| PyArrow 26.0.1; XGBoost 3.4.1 | Apache-2.0 |
| psutil 7.2.2; threadpoolctl 3.8.0 | BSD-3-Clause |
| FastAPI 0.168.0; Pydantic 2.14.4 | MIT |
| Uvicorn 0.56.0; Starlette 1.10.0; HTTPX 0.29.0 | BSD-3-Clause |
| Pytest 9.2.0; Ruff 0.17.7; setuptools 80.10.2 | MIT |
| Matplotlib 3.11.2 | Multiple component licenses; inspect installed notices before binary redistribution |
| lifelines 0.30.3 | MIT |
| nbformat 5.11.1; nbclient 0.11.0; ipykernel 7.4.0 | BSD family |

The Linux runtime lock uses `xgboost-cpu` rather than the Windows XGBoost
wheel. Its bundled notices and the Linux base-image packages need a separate
redistribution review before publishing images. The installed SciPy and
Matplotlib distributions report additional native/component notices.

## Direct frontend dependencies

| Group | Locked versions and reported licenses |
| --- | --- |
| Runtime | React/React DOM 19.3.1, React Router 7.18.7, TanStack Query 5.108.7, Recharts 3.11.3, Zod 4.6.7: MIT; Lucide React 1.91.0: ISC |
| Build and styling | Vite 8.4.3, Vitest 5.1.2, Tailwind CSS and its Vite plugin 4.3.5: MIT; TypeScript 5.9.3: Apache-2.0 |
| Testing | Playwright 1.66.0: Apache-2.0; Testing Library React 16.3.3, user-event 14.6.15, jest-dom 8.0.0, jsdom 31.3.0: MIT |
| Tooling/types | Biome 2.6.11: MIT OR Apache-2.0; Vite React plugin 6.3.1 and `@types/node` 26.6.12, `@types/react` 19.3.4, `@types/react-dom` 19.3.0: MIT |

The QueueLess favicon is a repository SVG. The UI uses system fonts and no
downloaded photos, stock art or external runtime font. Lucide icons and
Recharts graphics are rendered by the named dependencies. Repository research
figures and the selected screenshots were generated from this application;
the screenshots show fictional data and no operator credential. Preserve
applicable dependency copyright/license notices when distributing the app or
images. A full transitive and base-image notice bundle has **not** been made.
No third-party dependency source or binary is intentionally vendored in the
Git repository; package managers obtain dependencies separately under their
own licenses. This source release includes the QueueLess MIT notice. Before
distributing a built frontend, container image or model archive, inventory
every shipped transitive/native component and include its required notices.
The verified serving ZIP contains model and metadata files only; it does not
carry this source license or confer model-distribution permission.

## Source-license decision and alternatives reviewed

- **MIT:** short and permissive; permits commercial use, modification and
  redistribution while requiring preservation of copyright/license notices.
  It is a reasonable default for a portfolio source release. It does not
  expressly grant patent rights. [MIT terms](https://choosealicense.com/licenses/mit/)
- **Apache-2.0:** permissive with an express contributor patent grant,
  change-notice and applicable `NOTICE` requirements. Better if explicit patent
  terms matter, with more release paperwork.
  [Apache-2.0 terms](https://choosealicense.com/licenses/apache-2.0/)
- **Retain all rights:** with no license, public visibility does not generally
  grant reuse, modification or redistribution rights. It is valid if reuse is
  intentionally restricted, but makes portfolio collaboration harder.
  [No-license explanation](https://choosealicense.com/no-permission/)

**Selected for original source and written documentation:** MIT, with the
owner's confirmed copyright line. Keep this notice in substantial copies.
No model-binary, dataset or real-world-data distribution approval follows from
the source license. A future release asset must undergo a separate rights and
attribution check, including any serialized third-party components. The
package metadata does not override these boundaries.
