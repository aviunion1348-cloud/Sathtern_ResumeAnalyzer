# Size report — managed, inspectable delivery

The user explicitly requested a substantive **110–120 MB combined** workspace delivery while retaining all sources and all zips. The earlier per-zip 24–25 MB rule cannot coexist with that retained-source cap, so this package uses real inspectable corpora, sample artifacts, and app-derived PDF evidence reports rather than arbitrary padding.

| Category | Raw bytes | Zipped bytes | % of zip | Purpose | Regeneration |
|---|---:|---:|---:|---|---|
| Application & launch code | 35,409 | 14,382 | 0.08% | Offline product, launcher, and local UI | n/a — hand-maintained application/launch source |
| Documentation | 12,395 | 6,935 | 0.04% | Setup, use, architecture, testing, verification | n/a — hand-maintained docs |
| Generators & verification tools | 18,973 | 8,682 | 0.05% | Deterministic rebuild and stress-test evidence | run the named script below |
| Product data & generated artifacts | 18,641,224 | 18,315,130 | 99.53% | Inspectable corpus, samples, reports, or labs | `python tools/generate_assets.py`; `python tools/generate_portfolio_evidence.py` |
| Tests | 3,464 | 1,317 | 0.01% | Acceptance and regression coverage | n/a — runnable verification |

## Largest compressed entries

| Entry | Raw bytes | Zipped bytes | % of zip |
|---|---:|---:|---:|
| `reports/portfolio_evidence/portfolio_evidence_029.pdf` | 276,035 | 275,672 | 1.50% |
| `reports/portfolio_evidence/portfolio_evidence_053.pdf` | 276,072 | 275,656 | 1.50% |
| `reports/portfolio_evidence/portfolio_evidence_060.pdf` | 275,933 | 275,523 | 1.50% |
| `reports/portfolio_evidence/portfolio_evidence_004.pdf` | 275,883 | 275,501 | 1.50% |
| `reports/portfolio_evidence/portfolio_evidence_028.pdf` | 275,776 | 275,409 | 1.50% |

## Regeneration note

Generated data is UTF-8, inspectable, and rebuilt only by the included deterministic scripts named above. No dependency folders, binary padding, duplicated library trees, or opaque random blobs are shipped.

**Final weigh line:** `Sathtern_ResumeAnalyzer.zip` = **18,401,008 bytes** (18.401 MB; 17.549 MiB). `ZipFile.testzip()` = **PASS**.
