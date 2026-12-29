"""Production entrypoint used by gunicorn (see the backend Dockerfile CMD).

Running `gunicorn wsgi:app` imports this module, which first makes sure the
database schema exists, then exposes the Flask `app` object to gunicorn.
"""

from app import app, init_db

# init_db is idempotent, so it is safe even if gunicorn imports this per worker.
init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
