# Imvula OS

**Understand the risk. Prioritise the fix.**

Imvula OS is a unified cybersecurity and business platform built by Imvula Labs. It helps small businesses and organisations protect their digital assets, manage security risks, coordinate AI agents, and maintain compliance — all in one secure workspace.

## Live URLs

| Service | URL |
|---|---|
| **Public website** | https://zithaewarty-11.github.io/imvulalabs.github.io/ |
| **Platform (login)** | https://zithaewarty-11.github.io/imvulalabs.github.io/pages/login.html |
| **Backend API** | https://imvula-os-api-xs76.onrender.com |
| **API docs** | https://imvula-os-api-xs76.onrender.com/docs |

## Platform Modules

### Core
- **Authentication & RBAC** — JWT + Bcrypt, multi-tenant isolation, 7 roles (owner, admin, security_manager, analyst, compliance_officer, viewer, member)
- **Executive Dashboard** — org risk score (0-100), risk distribution, asset coverage
- **Operations Dashboard** — real-time counts and recent activity

### Quantum Shield AI (Protect)
- **Advanced Asset Inventory** — websites, APIs, servers, databases, SaaS apps; owners, categories, history, CRUD
- **Vulnerability Management** — severity, CVE references, business impact, remediation deadlines, verification status, evidence tracking, full audit history
- **Assessment Management** — 6 assessment types, findings, scope, authorisation proof, professional PDF reports

### Intelligence & Threat
- **Threat Intelligence Centre** — live CISA KEV feed (with caching + fallback), asset matching, NVD links
- **Intelligence Engine** — rules-based analysis of historical data (recurring patterns, slow remediation, compliance gaps)
- **Risk Intelligence Centre** — transparent scoring explained to users

### Operations
- **Incident Response Centre** — log, triage, assign, resolve incidents with full timeline
- **Compliance Readiness** — POPIA, NIST CSF, ISO 27001 control tracking with evidence and progress bars
- **Team Management** — invite, assign roles, view members
- **Notifications Centre** — in-app alerts with read/unread state

### AI & Automation
- **AI Security Assistant** — full-page chat interface, org-scoped, rate-limited, mock/DeepSeek provider switchable
- **Guardian AI** — agent registry with human approval gates and state machine
- **Automation Suite** — tasks with priorities, assignment, status

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Vanilla HTML/CSS/JS (GitHub Pages) |
| Backend | Python 3.12, FastAPI, SQLAlchemy |
| Database | PostgreSQL (production), SQLite (local/test) |
| Migrations | Alembic |
| Auth | JWT + Bcrypt |
| AI | Provider abstraction (mock / DeepSeek) |
| Hosting | Render (backend + DB), GitHub Pages (frontend) |

## Project Structure
imvulalabs.github.io/
├── index.html                     # Public marketing site
├── pages/                         # All platform pages
│   ├── login.html
│   ├── executive.html
│   ├── dashboard.html
│   ├── assessments.html
│   ├── assets.html
│   ├── vulnerabilities.html
│   ├── incidents.html
│   ├── compliance.html
│   ├── threat-intel.html
│   ├── intelligence.html
│   ├── ai-assistant.html
│   ├── team.html
│   ├── notifications.html
│   ├── reports.html
│   ├── knowledge.html
│   ├── privacy.html, terms.html
│   └── disclosure.html, methodology.html
├── js/                            # Frontend JavaScript
│   ├── imvula-config.js
│   ├── imvula-auth.js
│   ├── assessments.js
│   └── ai-assistant.js
├── imvula-os/backend/             # FastAPI backend
│   ├── app/
│   │   ├── api/                   # 12 route modules
│   │   ├── models/                # 12 SQLAlchemy models
│   │   ├── schemas/               # Pydantic schemas
│   │   ├── core/                  # config, database, security, permissions
│   │   └── services/              # threat intel feed
│   ├── alembic/                   # Migrations
│   └── tests/                     # 74+ tests
├── render.yaml                    # Render deployment config
└── README.md
## Local Development

```bash
# Backend
cd imvula-os/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # then edit .env with a real JWT_SECRET
alembic upgrade head
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Frontend (in a second terminal)
cd ~/projects/imvulalabs.github.io
python3 -m http.server 8080
