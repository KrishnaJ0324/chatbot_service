# Chatbot Service

A **hosted** chatbot service for static HTML websites. Developers don't clone this repo — they visit the service, create a chatbot, upload a doc, and paste one `<script>` tag.

You (the operator) host the backend once. Anyone can use it.

---

## What a developer sees (the customer flow)

```
1. Visits        https://your-service.com
2. Names their bot ("Brewline Cafe") → gets a dashboard URL
3. Uploads a PDF/TXT/MD describing their site
4. Copies the snippet → pastes it on their HTML.   Done.
```

Snippet:

```html
<script src="https://your-service.com/widget.js?siteId=<their-id>" defer></script>
```

Each developer gets their own `siteId`. Bots are isolated — site A's docs and conversations are invisible to site B.

---

## Hosting it (the operator flow)

### Local (dev / demo)

```powershell
.\quickstart.ps1            # Windows
./quickstart.sh             # macOS / Linux
```

Service is at **http://localhost:8000**. Try it:
1. Open http://localhost:8000 → create a chatbot named "Brewline Cafe"
2. You'll be redirected to `/admin?siteId=...` — bookmark it
3. Upload `demo/brewline_cafe.pdf`
4. Copy the snippet
5. Open `demo/cafe.html` (replace `YOUR_SITE_ID` with your real id) → chat works

### Public (let other developers use it)

The service is just FastAPI + Postgres. Any of these work:

| Platform | Notes |
|---|---|
| **Render** | Free web service + free Postgres add-on. Set `ANTHROPIC_API_KEY` in env vars. Build with the included Dockerfile. |
| **Fly.io** | `fly launch` from `backend/` with `flyctl postgres create`. |
| **Railway** | Connect repo, add Postgres service, set env vars. |
| **VPS** | Clone, run `docker compose up -d`, put nginx + Let's Encrypt in front. |

Required env vars on the host:
- `DATABASE_URL` — postgres connection string
- `ANTHROPIC_API_KEY` — your Anthropic key (you pay for all visitor chats)
- `ANTHROPIC_MODEL` — default `claude-haiku-4-5-20251001`

---

## Architecture

```
                visitor's browser (any website)
                          │
                          ▼  POST /sites/{siteId}/chat
            ┌─────────────────────────────┐
            │ FastAPI                     │
            │ /  /admin  /widget.js       │   ← landing + dashboard + JS
            │ /sites             POST     │   ← create a tenant
            │ /sites/{id}/docs   CRUD     │   ← upload knowledge base
            │ /sites/{id}/chat   POST/GET │   ← visitor conversations
            └────────────┬────────────────┘
                         │
                  PostgreSQL (multi-tenant: site_id on every row)
                         │
                  Anthropic Claude Haiku (system-prompt-stuffed)
```

The `widget.js` is a single vanilla-JS file. It:
- Reads `siteId` from its own `<script src=...?siteId=xyz>`
- Reads the backend host from the script's URL (auto-detect — no env vars)
- Posts to `/sites/{siteId}/chat`, persists `session_id` in localStorage keyed by site

---

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Landing page (developer onboarding) |
| GET | `/admin?siteId=…` | Per-site dashboard |
| GET | `/widget.js` | Embeddable widget (needs `?siteId=`) |
| POST | `/sites` | Create a site → `{id, name}` |
| GET | `/sites/{id}` | Site metadata |
| POST | `/sites/{id}/docs` | Upload doc (multipart) |
| GET | `/sites/{id}/docs` | List docs |
| DELETE | `/sites/{id}/docs/{doc_id}` | Soft-delete |
| POST | `/sites/{id}/chat` | `{session_id?, message}` → `{session_id, reply}` |
| GET | `/sites/{id}/chat/{session_id}` | History |
| GET | `/health` | Liveness |

---

## Repo layout

```
final_year_project/
├── quickstart.{ps1,sh}             one-command local setup
├── docker-compose.yml              postgres + backend
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── routers/{sites,docs,chat,pages}.py
│   │   ├── services/{parser,claude}.py
│   │   ├── models.py / schemas.py / prompts.py
│   └── static/
│       ├── landing.html            sign-up / onboarding
│       ├── admin.html              per-site dashboard
│       └── widget.js               embeddable bubble
└── demo/
    ├── cafe.html                   sample site (replace YOUR_SITE_ID)
    ├── brewline_cafe.pdf           sample knowledge base
    └── generate_cafe_pdf.py
```

---

## Trade-offs / what's intentionally missing

This is a **minimum viable SaaS**:

- **No accounts.** The `siteId` UUID is the credential — whoever has it can manage that bot. (Same model as Plausible analytics.) Add proper auth before charging money.
- **No usage limits.** Every site uses your shared Anthropic key. Add per-site rate limits / quotas before opening to the world.
- **No billing.** No Stripe, no plans.
- **No streaming, no vector DB.** Doc text is stuffed into Claude's system prompt with prompt caching. Fine up to ~400K chars total per site.

These are all designed to be additive — the schema already has `site_id` everywhere, so adding a `User` table later is a pure foreign-key addition.

---

## Migration note

If you're upgrading an existing local install: the schema changed (added `site_id`). Wipe and recreate:

```bash
docker compose down -v
docker compose up --build
```
