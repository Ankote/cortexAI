# CortexAI frontend

React + Vite interface for the CortexAI backend ("Warm Paper" design).
Pages: log in, sign up, "check your email", email verification, and one workspace
(ask a question + your library).

## Run it

```bash
cd frontend
npm install
npm run dev          # http://localhost:5173
```

Keep the Django backend running on `http://localhost:8000` (`docker compose up -d`).
In development, Vite forwards every `/api/...` request to Django, so you do not need CORS settings.
To use another backend address: `VITE_PROXY_TARGET=http://host:port npm run dev`.

## How sign-up and login work with your backend

```
Sign up  ->  POST /api/accounts/register/  {email, username, password}   (account is inactive)
         ->  email with a link to  http://localhost:5173/verify/<id>/<token>
Verify   ->  this page calls GET /api/accounts/verify/<id>/<token>/       (account becomes active)
Log in   ->  POST /api/token/  {email, password}  ->  {access, refresh}
```

The backend uses `USERNAME_FIELD = "email"`, so people log in with their email.
The verification link must point to the **frontend** (port 5173), not to the API.
This needs a small backend change: set `FRONTEND_URL` and use it in the email.
All paths are in `src/config.js`.

## Optional backend change: source excerpts

The footnotes show the text of each source if the API sends an `excerpt` field.
In `answer_question` (generation.py), add one line to each source dictionary:

```python
"excerpt": chunk.content[:300],
```

## How it is organised

| File | Job |
|---|---|
| `src/config.js` | Backend paths and limits, in one place |
| `src/api.js` | One `fetch` wrapper: token header, readable errors, 401 handling |
| `src/auth.jsx` | Login state (context) and log in / sign up / log out |
| `src/pages/Workspace.jsx` | Loads documents, polls while a document is processing |
| `src/pages/VerifyEmail.jsx` | Opened from the email link, activates the account |
| `src/components/AskPanel.jsx` | Question box, answer with citation numbers, footnotes |
| `src/components/Library.jsx` | Upload (click or drag), status chips, remove |

## Design decisions worth knowing (good for interviews)

- **Polling.** While any document is `pending` or `processing`, the page reloads the list every 3 seconds.
  Today the backend processes during the upload request, so this does little.
  When ingestion moves to Celery, the same code gives live status with no change.
- **Refusals look different.** When the API returns no sources, the answer is shown as a quiet
  "I don't know" in italics, with no footnotes.
- **Token in localStorage.** Simple, and fine for a portfolio project. In production, prefer an
  httpOnly cookie, because any XSS bug can read localStorage.
- **No state library.** The app has two pieces of shared state (login and documents). React state
  and one context are enough.
