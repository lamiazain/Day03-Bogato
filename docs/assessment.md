# Assessment — evidence checklist

Fill this in as you go. For every row marked **📷**, drop the screenshot into
`screenshots/` and replace the placeholder image link with your file. Tick the
box when done.

> Name files clearly, e.g. `screenshots/05-branch-protection.png`.

---

## A. Git & GitHub

- [ ] **Repo initialised** on `main`, first commit made.
- [ ] 📷 **`.gitignore` works** — output of `git check-ignore -v .env` (or
      `git status` showing `.env` is not listed).

  `![gitignore proof](screenshots/01-gitignore.png)`

- [ ] 📷 **Remote repository on GitHub**, `main` pushed.

  `![remote repo](screenshots/02-remote-repo.png)`

- [ ] **Remote validated** — paste the output of `git remote -v` and
      `git ls-remote origin` below:

  ```
  (paste here)
  ```

- [ ] 📷 **Collaborator invited** with Write access (Settings → Collaborators).

  `![collaborator](screenshots/03-collaborator.png)`

## B. Branching & documentation

- [ ] Worked on a **feature branch**, not directly on `main`.
- [ ] **`docs/journal.md`** started and kept up to date.
- [ ] 📷 **Pull Request opened** from your branch into `main`.

  `![pull request](screenshots/04-pull-request.png)`

## C. Containerisation

- [ ] **Backend `Dockerfile`** is multi-stage (builder → slim runtime), runs as
      a non-root user, starts gunicorn.
- [ ] **Frontend `Dockerfile`** is multi-stage (`node` build → `nginx` serve).
- [ ] **`.dockerignore`** present for each service.
- [ ] 📷 **Image sizes** — `docker image ls` showing both images built.

  `![images](screenshots/05-images.png)`

## D. Orchestration & running

- [ ] **`docker-compose.yml`** wires frontend + backend + postgres on one
      network with healthchecks/`depends_on`.
- [ ] 📷 **App works via Compose** — browser at `http://localhost:8080` showing
      the counter, plus `docker compose ps` all healthy.

  `![compose running](screenshots/06-compose-running.png)`

- [ ] 📷 **App works via manual `docker run`** (no Compose).

  `![manual run](screenshots/07-manual-run.png)`

- [ ] 📷 **Logs on the host via volume mount** — `tail` of
      `logs/backend/app.log`. State the path you mounted:

  `Path: ______________________`

  `![logs](screenshots/08-logs.png)`

## E. Protect the trunk

- [ ] 📷 **Branch protection rule** on `main` (PR required, no direct push, no
      deletion, no force-push).

  `![branch protection](screenshots/09-branch-protection.png)`

- [ ] 📷 **Direct push rejected** — the `protected branch` error from
      `git push origin main`.

  `![push rejected](screenshots/10-push-rejected.png)`

- [ ] 📷 **`production` environment** with a required reviewer and
      branch-restricted deployments.

  `![production environment](screenshots/11-production-env.png)`

## F. CI/CD

- [ ] **CI workflow** present under `.github/workflows/`: lint + test +
      credential scan on every PR.
- [ ] 📷 **CI green on a PR** (`gh pr checks` or the PR's Checks tab).

  `![ci green](screenshots/12-ci-green.png)`

- [ ] **CD workflow** present: on merge to `main`, bound to `production`,
      builds/pushes images and edits only the `image:` tag in
      `docker-compose.yml`.
- [ ] 📷 **CD deploy run** + the changed `image:` line in `docker-compose.yml`.

  `![cd deploy](screenshots/13-cd-deploy.png)`

---

## Self-check before submitting

- [ ] No secrets committed (no real `.env`, keys, or passwords in history).
- [ ] `docs/journal.md` describes every stage in my own words.
- [ ] Every 📷 row above has a real screenshot in `screenshots/`.
- [ ] The app runs from a clean clone with `cp .env.example .env &&
      docker compose up -d --build`.
