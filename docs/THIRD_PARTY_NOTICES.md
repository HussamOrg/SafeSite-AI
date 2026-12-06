# Third-party notices

This inventory does not license SafeSite original code or clear dataset rights. See LICENSING_ASSESSMENT.md. Retain upstream notices in distributed dependencies and corresponding-source releases. Generated from installed metadata on 7 December 2026.

## Frontend runtime assets

| Package | Version | Declared license |
|---|---|---|
| react | 19.3.1 | MIT |
| react-dom | 19.3.1 | MIT |
| scheduler | 0.28.0 | MIT |
| lucide-react | 0.468.0 | ISC |
| swagger-ui-dist | 5.36.0 | Apache-2.0 |

Full frontend notices are retained in `cloud/notices/`. Build-tool licenses remain in the locked npm dependencies.

## Python deployment dependencies

| Package | Version | Metadata license |
|---|---|---|
| annotated-doc | 0.0.7 | MIT |
| annotated-types | 0.8.0 | MIT |
| anyio | 4.16.0 | MIT |
| certifi | 2026.11.20 | MPL-2.0 |
| charset-normalizer | 3.5.3 | MIT |
| click | 8.5.1 | BSD-3-Clause |
| contourpy | 1.4.0 | BSD-3-Clause |
| cycler | 0.12.1 | See upstream distribution license text |
| fastapi | 0.165.2 | MIT |
| filelock | 4.2.4 | MIT |
| fonttools | 4.69.1 | MIT |
| fsspec | 2026.9.0 | BSD-3-Clause |
| h11 | 0.16.0 | MIT |
| httpcore | 1.0.9 | BSD-3-Clause |
| httpx | 0.29.0 | BSD-3-Clause |
| idna | 3.21 | BSD-3-Clause |
| Jinja2 | 3.1.6 | See upstream distribution notices |
| kiwisolver | 1.5.1 | See upstream distribution license text |
| MarkupSafe | 3.0.3 | BSD-3-Clause |
| matplotlib | 3.11.2 | See upstream distribution license text |
| mpmath | 1.3.0 | BSD |
| networkx | 3.7 | BSD-3-Clause |
| numpy | 2.5.4 | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 |
| nvidia-ml-py | 13.615.71 | BSD |
| opencv-python-headless | 5.1.0.95 | Apache 2.0 |
| opentelemetry-api | 1.46.1 | Apache-2.0 |
| packaging | 26.4 | Apache-2.0 OR BSD-2-Clause |
| pillow | 13.0.0 | MIT-CMU |
| polars | 2.2.0 | See upstream distribution license text |
| polars-runtime-32 | 2.2.0 | See upstream distribution notices |
| psutil | 7.2.2 | BSD-3-Clause |
| pydantic | 2.14.4 | MIT |
| pydantic_core | 2.50.5 | MIT |
| pyparsing | 3.3.3 | MIT |
| python-dateutil | 4.0.0 | BSD-3-Clause |
| python-multipart | 0.0.34 | Apache-2.0 |
| requests | 2.34.2 | Apache-2.0 |
| setuptools | 78.1.0 | See upstream distribution notices |
| SQLAlchemy | 2.1.10 | MIT |
| starlette | 1.10.0 | BSD-3-Clause |
| sympy | 1.14.0 | BSD |
| torch | 2.15.0+cpu | Apache-2.0 AND Apache-2.0 WITH LLVM-exception AND BSD-2-Clause AND BSD-3-Clause AND BSL-1.0 AND ISC AND MIT AND Zlib |
| torchvision | 0.29.2+cpu | BSD |
| typing-inspection | 0.4.5 | MIT |
| typing_extensions | 4.16.0 | PSF-2.0 |
| tzdata | 2026.6 | Apache-2.0 |
| ultralytics-opencv-headless | 8.4.227 | AGPL-3.0 |
| ultralytics-platform | 0.1.135 | AGPL-3.0-only |
| ultralytics-thop | 2.2.5 | AGPL-3.0 |
| urllib3 | 2.8.0 | MIT |
| uvicorn | 0.55.0 | BSD-3-Clause |

Python distributions install their individual license files with the runtime. The headless Ultralytics distribution retains the upstream AGPL obligations; switching package names does not avoid them. `cloud/notices/AGPL-3.0.txt` contains the complete license. CPU PyTorch includes its own third-party notices; preserve the wheel notices when redistributing the environment.

Dataset attribution and unresolved upstream terms are documented separately in DATASET_ATTRIBUTION.md. The model is not included in the source package. No Enterprise license is implied.
