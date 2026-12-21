# Nexora Brain — UI/UX Page Plan

## 1. Design Direction
- Clean, modern enterprise SaaS aesthetic with **dark and light theme toggle**.
- Restrained motion, crisp hairline borders, generous whitespace, and clear source-citation badges.
- Designed so a non-technical HR manager, consultant, or founder can upload a PDF and ask a question within 60 seconds.

## 2. Page Inventory (12 Planned Pages)

| # | Route | Page | Phase | Core Purpose |
| --- | --- | --- | --- | --- |
| 1 | `/` | Landing Page | P0 | Value prop, demo preview, pricing hypotheses, CTA |
| 2 | `/login` | Login | P0 | Email/password & OAuth login with validation |
| 3 | `/register` | Registration | P0 | Account creation + workspace onboarding |
| 4 | `/dashboard` | Main Dashboard | P0 | Quick upload, recent documents, recent chats, quick metrics |
| 5 | `/documents` | Document Management | P0 | Upload dropzone, status badges, search, delete |
| 6 | `/chat` | AI Chat Interface | P0 | Natural-language Q&A with expandable citation side-panel |
| 7 | `/conversations` | Conversation History | P0 | Browse, resume, and filter past threads |
| 8 | `/analytics` | Usage Analytics | P1 | Documents indexed, queries used, quota bar |
| 9 | `/settings` | User Settings | P1 | Profile, theme toggle, password/session management |
| 10 | `/settings/organization` | Organization Settings | P1 | Workspace name, members, RBAC invites |
| 11 | `/billing` | Subscription Management | P2 | Current plan, upgrade modal, invoice history |
| 12 | `/admin` | Admin Dashboard | P1/P2 | Org-level health, audit logs, error monitoring |

## 3. Required UI States (Every Data View)
- **Loading:** Skeleton rows or typing indicator (never blank screens).
- **Empty:** Friendly illustration + single clear primary CTA (e.g., "Upload your first PDF").
- **Error:** Actionable human-readable message + retry button.
- **Form Validation:** Inline field-level feedback before submission.
- **Accessibility:** Keyboard navigable, proper contrast ratios, ARIA labels on icon buttons.
