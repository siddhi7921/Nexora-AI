# NEXORA AI — Business Plan & Go-To-Market Strategy

## 1. Executive Summary

NEXORA AI is a bootstrapped, solo-founder AI/ML technology startup building practical AI automation and document intelligence for small and medium-sized businesses (SMBs) in India first, with global SaaS readiness. Rather than building an unvalidated "AI for everything" platform, NEXORA AI uses a **two-engine model**:
- **Engine A (AI Automation Services):** Fast, standardized automation implementations (₹2,999–₹7,999 pilot pricing) to generate immediate revenue, fund infrastructure, and collect real customer workflows.
- **Engine B (AI SaaS — Nexora Brain):** A multi-tenant, citation-grounded Retrieval-Augmented Generation (RAG) platform that turns company PDFs, SOPs, contracts, and policies into an instant internal Q&A assistant.

## 2. Market Research & Competitor Landscape (Evidence-Based)

Based on current public pricing and market observations for AI Document Intelligence / RAG SaaS targeting Indian SMBs:

| Competitor Category | Examples | Typical Pricing (India SMB) | Strengths | Gaps / Opportunity for Nexora AI |
| --- | --- | --- | --- | --- |
| **Global Hyperscaler APIs** | Azure Document Intelligence, Google Vertex AI Search, AWS Bedrock KB | Pay-per-page (~₹0.80–₹2.50/page) + cloud infra | Enterprise compliance, high scale | Too complex for non-technical SMBs to set up & maintain |
| **Off-the-Shelf RAG SaaS** | Chatbase, CustomGPT, Dust, Document.AI | Free/Starter ₹0–₹2,000/mo; Pro ₹4,000–₹15,000/mo; Growth ₹20,000–₹50,000/mo | Fast self-serve onboarding | USD-oriented per-seat pricing traps; weak local workflow support |
| **Boutique AI Agencies** | Regional Indian LangChain/LlamaIndex integrators | PoC ₹80,000–₹2,00,000; Production ₹2,50,000–₹9,00,000 | Deep ERP/CRM/WhatsApp customization | Out of reach for micro-SMBs & startups needing quick wins |

### Key Market Signals
1. **Anti-per-seat sentiment:** Indian SMBs prefer flat monthly tiers or clear usage limits (documents/pages/queries) over expensive Western per-seat pricing.
2. **WhatsApp & simplicity matter:** Non-technical teams need dead-simple interfaces and eventually WhatsApp/email touchpoints (planned for P2+).
3. **Trust & data sovereignty:** With India's DPDP Act awareness rising, businesses ask where documents live, who can access them, and whether answers are verifiable via citations.

## 3. Customer Pain Points

- Employees waste hours searching scattered PDFs (SOPs, HR policies, client contracts, vendor agreements, syllabi, compliance manuals).
- Generic chatbots hallucinate answers without pointing to the exact source page/paragraph.
- Small businesses cannot afford ₹2L–₹9L custom AI agency builds.
- Recruitment agencies and consulting firms repeatedly read resumes, JDs, and client briefs manually.

## 4. Target Customer Profile (ICP)

**Recommended First Beachhead Segment:** **Boutique Recruitment Agencies, Consulting Firms & Small IT/Service Companies (5–50 employees) in India.**

Why this segment first?
- High volume of PDFs (resumes, job descriptions, client SOWs, SOPs, internal wikis).
- Fast decision-making directly with founders/managing partners (no 6-month enterprise procurement).
- Willing to pay ₹2,999–₹7,999 for an immediate workflow fix and ₹499–₹1,999/month for a reliable document Q&A tool.

Secondary segments (Month 6+): Educational institutions (handbooks, question banks), CA/legal/compliance offices, document-heavy SMBs.

## 5. Business Model (Two Engines)

### Engine A: Standardized AI Automation Services
Start with **3 standardized offers** only (avoid custom scope creep):
1. **PDF / Resume Screening & Summary Pipeline** — Automated parsing, scoring, and structured CSV/report export.
2. **AI Email / Lead Triage Assistant** — Draft replies, classify inbound inquiries, summarize threads.
3. **Internal Knowledge Bot Setup** — Ingest company SOPs/FAQs into Nexora Brain and onboard the team.

Introductory pilot pricing: **₹2,999–₹7,999** per implementation.

### Engine B: SaaS — Nexora Brain
- **Starter (₹499/mo):** Individual/micro-team validation tier with strict document/query caps.
- **Business (₹1,999/mo):** Small team workspace with higher quotas and OCR support.
- **Enterprise (Custom):** Dedicated deployment, integrations, and custom SLAs.

*(See `financial_plan.md` for unit economics and margin guardrails.)*

## 6. Competitive Advantage & Positioning

- **Grounded Citations First:** Every answer links back to the exact document and page/snippet.
- **Predictable INR Pricing:** Flat tiered pricing with transparent usage caps (no surprise USD per-seat bills).
- **Hybrid Service-to-SaaS Wedge:** Engine A pays the bills early and converts service clients into sticky Engine B subscribers.

## 7. Key Business Risks & Mitigations

| Risk | Likelihood | Mitigation |
| --- | --- | --- |
| Brand/trademark conflict on "Nexora AI" | High | Conduct IP India + MCA clearance before spending money; prepare backup names |
| LLM/OCR costs eroding ₹499/mo margin | Medium | Enforce hard caps on pages, OCR pages, and monthly queries; use cheap/free-tier models |
| Scope creep in solo-founder services | High | Offer only 3 standardized packages with written deliverables |
| Low initial conversion | Medium | Talk to 100 contacts, run 20 discovery calls, iterate on real objections |
| Hallucinations breaking customer trust | High | Strict RAG grounding prompt + "Not found in uploaded documents" fallback + citations |

## 8. Go-To-Market & Customer Acquisition Plan

**Initial Funnel Target (First 90 Days of Launch):**
- 100 relevant business contacts identified
- 20 meaningful conversations (LinkedIn DM / email / warm intro)
- 5 live product demonstrations (15-minute Nexora Brain walkthrough)
- 1–3 paying pilot customers

### Primary Channels
1. **LinkedIn** (founder build-in-public posts, short demo clips, targeted outreach)
2. **Direct business outreach** (founders of 5–50 person IT/consulting/recruitment firms)
3. **Startup communities & local networking**
4. **GitHub & clean landing page** for credibility

### Ready-to-Use LinkedIn Launch Draft
> Most small teams lose hours every week hunting through PDFs, SOPs, resumes, and client contracts.
>
> I'm building **Nexora Brain** — a simple workspace where you upload your documents, ask questions in plain English, and get accurate answers **with exact source citations**.
>
> Looking for **3–5 pilot teams** (recruitment agencies, consulting firms, startups, IT teams) to test it hands-on and shape the roadmap. DM me **"DEMO"** for a quick 10-minute walkthrough.

### Cold Outreach Template
> Hi [Name], I noticed [Company] works heavily with [resumes/contracts/SOPs].
> We're running a small pilot for **Nexora Brain**, an AI document assistant that lets your team ask questions across your PDFs and get cited answers in seconds — without replacing your current tools.
> Open to a 10-minute demo this week to see if it saves your team time?

### 10-Minute Demo Script
1. **0–2 min:** Confirm their #1 document bottleneck.
2. **2–5 min:** Upload 1 sample PDF live (or pre-loaded redacted sample) and ask 2 real questions.
3. **5–7 min:** Highlight exact source citations and the "I don't know" anti-hallucination behavior.
4. **7–9 min:** Show Starter (₹499/mo) / Business (₹1,999/mo) or Automation Pilot (₹2,999–₹7,999).
5. **9–10 min:** Close for a 7-day pilot with clear success criteria.
