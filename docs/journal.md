# My lab journal

Record every step you take, in your own words. One short entry per stage is
enough — this is graded.

## Stage A — Git & GitHub
- (e.g.) Ran `git init`, set default branch to main.
- Verified `.env` is ignored with `git check-ignore -v .env`.
- Created remote repo and pushed. Validated with `git ls-remote origin`.
- Invited __________ as a collaborator (Write).

## Stage B — Branching & docs
- Created branch __________ and started this journal.
- Opened PR #__.

## Stage C — Containerisation
- Backend Dockerfile: builder stage does ______; runtime stage does ______.
- Frontend Dockerfile: build stage ______; serve stage ______.

## Stage D — Compose & running
- Services + network: ______.
- Log volume mount path on host: ______.
- Ran with Compose and manually with `docker run`.

## Stage E — Branch protection & environment
- Protection rules I enabled: ______.
- Confirmed a direct push to main is rejected.
- production environment reviewer: ______.

## Stage F — CI/CD
- CI jobs: ______ (lint), ______ (test), ______ (secret scan).
- CD: builds/pushes images, then edits the image tag in docker-compose.yml.
- What each stage taught me: ______.
