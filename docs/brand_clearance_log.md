# Brand Clearance Log

> **Status:** UNRESOLVED — Legal clearance pending. Do **not** purchase domains, register companies, or publish marketing materials under either codename until IP India & MCA searches are completed.

| Date | Codename | Status | Known Conflict / Risk |
| --- | --- | --- | --- |
| 2026-12-21 | **NEXORA AI** | Superseded working name | Multiple existing entities in India (*Nexora AI Technologies Private Limited*, *Nexora AI Solutions LLP*), Class 9/42 trademark filings, and domains `nexoraai.co.in`, `nexoraai.co`, `nexoraaitech.com`. |
| 2026-12-21 | **KLYNTARA** / **KLYNTARA Brain** | Provisional internal working name | Preliminary web search surfaced an existing **KLYNTARA AI** product. Treat as an unresolved brand-conflict risk. |

## Engineering Safeguard
Both backend (`apps/api/app/core/config.py`) and frontend (`apps/web/src/brand.ts`) use centralized, replaceable brand constants so the final cleared name can be substituted in one place without rewriting application logic.
