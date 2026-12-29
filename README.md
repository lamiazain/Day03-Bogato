# DevOps Lab & Assessment — 3-Tier Visitor Counter

You have been given a small, working **3-tier application**. Your job is to take
it through the whole software delivery lifecycle **yourself**: version control,
GitHub, branch protection, containerisation, orchestration, and CI/CD.

The application code is done. **What you build is the DevOps around it** — the
`Dockerfile`s, `docker-compose.yml`, `.gitignore`, `.dockerignore`, and the
GitHub Actions workflows are *not* included. Creating them is the assessment.

> Read this whole README before you start. It defines the environment
> variables, explains how the three tiers connect, lists exactly what you must
> deliver, and gives you a command guide.

---

## 1. The application

A visitor counter. Clicking a button increments a number stored in a database.
Tiny on purpose — the lesson is the workflow, not the code.

```
   Browser
      │  HTTP :8080
      ▼
┌───────────────┐   /api/*     ┌───────────────┐   SQL :5432  ┌───────────────┐
│   frontend    │ ───────────▶ │    backend    │ ───────────▶ │   database    │
│ nginx (static)│   proxied    │ Flask/gunicorn│   psycopg2   │  PostgreSQL   │
│   TIER 1      │              │   TIER 2      │              │   TIER 3      │
│ presentation  │              │ application   │              │    data       │
└───────────────┘              └───────────────┘              └───────────────┘
```

| Folder | Tier | What it is | Runtime image you will base it on |
|--------|------|------------|-----------------------------------|
| `frontend/` | 1 — presentation | nginx serving static files built by esbuild | `nginx` (after a `node` build stage) |
| `backend/`  | 2 — application  | Flask API run by gunicorn | `python` (slim) |
| *(none)*    | 3 — data         | PostgreSQL | official `postgres` image — no Dockerfile needed |

---

## 2. How everything connects

This is the single most important thing to understand before you write the
Compose file.

| From | To | How | Notes |
|------|----|-----|-------|
| Browser | frontend | `http://localhost:8080` | the only port you publish to the host |
| frontend (nginx) | backend | `proxy_pass http://backend:8000` | see `frontend/nginx.conf`; `backend` is the Compose **service name**, resolved by Docker's internal DNS |
| backend | database | `psycopg2.connect(host=DB_HOST …)` | `DB_HOST=db` → the `db` service |

Rules of a 3-tier app, which your Compose file must respect:

- The **browser never talks to the backend or database directly** — only to the
  frontend. All API traffic goes through the nginx `/api/` proxy.
- The **backend never serves HTML** — it only answers `/api/*` JSON.
- The **database port is never published to the host** — only the backend
  reaches it, over the private Compose network.
- Service names (`frontend`, `backend`, `db`) are the hostnames. Pick them in
  Compose and they must match `nginx.conf` (`backend`) and `DB_HOST` (`db`).

API endpoints the backend exposes (handy for your healthcheck and testing):

| Method | Path | Purpose |
|--------|------|---------|
| GET  | `/api/health` | liveness + DB reachability (use for the Docker healthcheck) |
| GET  | `/api/visits` | read the current count |
| POST | `/api/visits` | increment and return the count |

---

## 3. Required environment variables

The app is 12-factor: **all configuration comes from environment variables**,
nothing is hard-coded. Copy `.env.example` to `.env` and fill it in. Your
Compose file passes these into the containers.

### Database service (`postgres`)
| Variable | Example | Meaning |
|----------|---------|---------|
| `POSTGRES_DB` | `appdb` | database to create on first boot |
| `POSTGRES_USER` | `appuser` | database user |
| `POSTGRES_PASSWORD` | *(strong secret)* | database password |

### Backend service
| Variable | Default in code | Meaning |
|----------|-----------------|---------|
| `DB_HOST` | `db` | hostname of the database = the Compose service name |
| `DB_PORT` | `5432` | database port |
| `DB_NAME` | `appdb` | must match `POSTGRES_DB` |
| `DB_USER` | `appuser` | must match `POSTGRES_USER` |
| `DB_PASSWORD` | `changeme` | must match `POSTGRES_PASSWORD` |
| `LOG_DIR` | `/var/log/app` | directory the app writes `app.log` to — **mount this as a volume** so you can read logs on the host |
| `APP_PORT` | `8000` | port gunicorn listens on inside the container |

### Frontend service
No environment variables. It needs the backend reachable at `backend:8000`
(configured in `nginx.conf`).

> The backend defaults let it boot even if a variable is missing, but for the
> assessment you must set them explicitly — do not rely on the defaults, and
> never commit real secrets.

---

## 4. What you must deliver (the Lab Request)

Do these in order. For each ✎ item, **capture a screenshot** and place it in
`docs/screenshots/`, then reference it in `docs/assessment.md` (a checklist is
provided there).

**A. Git & GitHub**
1. Read this README (you're doing it).
2. `git init` and set the default branch to `main`.
3. **Create a `.gitignore`** (see §5 for what to exclude). Prove `.env` is
   ignored. ✎
4. Make a clean first commit.
5. Create a **remote repository on GitHub** and push `main`. ✎ (repo page)
6. **Validate** the remote (`git remote -v`, `git ls-remote origin`).
7. **Invite one collaborator** (a classmate) as a contributor with *Write*
   access. ✎ (Collaborators page)

**B. Branching & documentation**
8. Stop working on `main`. Create a feature branch for every change.
9. Create a **`/docs` folder** and keep a journal (`docs/journal.md`) of the
   steps you did from the start.
10. Open a **Pull Request** for your branch. ✎ (the PR)

**C. Containerisation (you write these files)**
11. Write a **multi-stage `Dockerfile` for the backend** (builder stage → slim
    runtime, non-root user, gunicorn `CMD`).
12. Write a **multi-stage `Dockerfile` for the frontend** (`node` build stage →
    `nginx` serve stage).
13. Write a **`.dockerignore`** for each service (see §6).

**D. Orchestration & running**
14. Write a **`docker-compose.yml`** that wires all three tiers: the two
    services you built plus the official `postgres` image, on one network, with
    `depends_on`/healthchecks so the DB is ready before the backend.
15. **Mount a volume for logs** so `LOG_DIR` (`/var/log/app`) appears on the
    host (e.g. `./logs/backend`). Do the same for nginx logs. ✎ (`tail` of the
    host log file)
16. Run it **both ways** and show the app working at `http://localhost:8080`: ✎
    - with `docker compose up -d --build`, and
    - with manual `docker run` on a user-defined network (no Compose).

**E. Protect the trunk**
17. Add **branch protection on `main`**: require a PR, require review, block
    direct pushes, block deletion and force-push. ✎ (the rule)
18. Prove a direct `git push origin main` is **rejected**. ✎ (the error)
19. Create a **`production` environment** with a required reviewer and restrict
    deployments to the `main` branch. ✎ (the environment settings)

**F. CI/CD (you write the workflows under `.github/workflows/`)**
20. **CI** — runs on every PR to `main`: install deps, **lint**, run the
    **tests** (`backend/test_app.py` is provided), and **scan for committed
    credentials** (e.g. gitleaks). ✎ (green checks on a PR)
21. **CD** — runs after a merge to `main`, bound to the `production`
    environment: build and push the images, then **edit only the image name/tag
    in `docker-compose.yml`** and commit it back. That compose edit is "the
    deploy" for this lab. ✎ (the deploy run + the changed `image:` line)

See `docs/assessment.md` for the full evidence checklist.

---

## 5. Files that must NOT be pushed to GitHub (your `.gitignore`)

These are either secret, machine-generated, or re-created on every run. Exclude
them — committing them is a common failure point:

- **Secrets / env:** `.env` (keep `.env.example` tracked — it has no secrets).
- **Logs:** the whole `logs/` directory (created by your volume mounts).
- **Python:** `__pycache__/`, `*.pyc`, `.venv/`, `.pytest_cache/`.
- **Node:** `frontend/node_modules/`, `frontend/dist/` (build output).
- **OS/editor:** `.DS_Store`, `.idea/`, `.vscode/`.

Keep `frontend/package-lock.json` tracked — it pins the exact Node dependency
versions.

## 6. Files that must NOT go in the Docker image (your `.dockerignore`)

A smaller image is faster and safer. Keep build junk, secrets, and anything only
needed for development out of the build context:

- `.env`, `*.log`, `logs/`
- `__pycache__/`, `.pytest_cache/`, `.venv/` (backend)
- `node_modules/`, `dist/` (frontend — the build stage regenerates them)
- **Test & dev-only files:** `backend/test_app.py`, `backend/setup.cfg`,
  `frontend/frontend.test.mjs` — tests run in CI, not in production, so they
  should not bloat the runtime image.

Tie-in with dependencies: there is a **single `backend/requirements.txt`** with
*runtime* deps only. Test/lint tools (pytest, flake8, black) are **not** in it —
you install those in your CI job, so they never end up in the image.

---

## 7. Command guide

Reference only — the point is that *you* run and understand these.

### Git
```bash
git init
git branch -M main
git add . && git commit -m "chore: initial import"
git switch -c feature/my-change      # new branch
git status
git check-ignore -v .env             # prove .env is ignored
```

### GitHub (via the `gh` CLI — set it up yourself: `gh auth login`)
```bash
gh auth status                                   # validate you're logged in
gh repo create <name> --private --source=. --push
git remote -v && git ls-remote origin            # validate the remote
# invite a collaborator with write access:
gh api -X PUT repos/<owner>/<repo>/collaborators/<user> -f permission=push
gh pr create --fill --base main                  # open a PR
```

### Branch protection & environment (CLI option — or use the web Settings UI)
```bash
# Protect main (adjust the check names to match YOUR workflow job names):
gh api -X PUT repos/<owner>/<repo>/branches/main/protection \
  -H "Accept: application/vnd.github+json" -f 'required_pull_request_reviews[required_approving_review_count]=1' \
  -F enforce_admins=false -F allow_force_pushes=false -F allow_deletions=false -F restrictions=
# Create the production environment:
gh api -X PUT repos/<owner>/<repo>/environments/production
```
(Web UI: **Settings → Branches** for protection, **Settings → Environments**
for `production`. The status-check names appear only after your CI has run once.)

### Docker (after you write the Dockerfiles)
```bash
docker build -t visitor-backend:local ./backend
docker build -t visitor-frontend:local ./frontend
docker image ls                                  # compare image sizes
```

### Run with Compose (after you write docker-compose.yml)
```bash
cp .env.example .env
docker compose up -d --build
docker compose ps
curl -s localhost:8080/api/health
tail -f logs/backend/app.log                     # logs via your volume mount
docker compose down          # add -v to also delete the database volume
```

### Run manually without Compose (demonstrate you can)
```bash
docker network create labnet
docker run -d --name db --network labnet \
  -e POSTGRES_DB=appdb -e POSTGRES_USER=appuser -e POSTGRES_PASSWORD=changeme \
  -v db_data:/var/lib/postgresql/data postgres:16-alpine
docker run -d --name backend --network labnet \
  -e DB_HOST=db -e DB_USER=appuser -e DB_PASSWORD=changeme -e DB_NAME=appdb \
  -v "$PWD/logs/backend:/var/log/app" visitor-backend:local
docker run -d --name frontend --network labnet -p 8080:80 \
  -v "$PWD/logs/nginx:/var/log/nginx" visitor-frontend:local
```

### Local dev tools (install only when you need them; keep out of the image)
```bash
# Backend (Python):
python -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements.txt
pip install pytest flake8 black         # dev tools, installed ad hoc / in CI
cd backend && pytest -v && flake8 .

# Frontend (Node): tests use the built-in runner + jsdom (a dev-only dependency)
cd frontend && npm install && npm test  # runs frontend.test.mjs
```

---

## 8. Submission

Your repository, when done, should contain: the app code, **your** `.gitignore`,
`.dockerignore` files, `Dockerfile`s, `docker-compose.yml`, `.github/workflows/`,
and a filled-in `docs/` folder (journal + `assessment.md` with screenshots).
Grading evidence lives in `docs/assessment.md`.
