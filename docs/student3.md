# Student 3 — user features and authentication

This implementation extends the existing PostgreSQL schema and React/FastAPI
application. No schema replacement or migration is required.

## Features and requirements

| Requirement | Implementation |
| --- | --- |
| FR-20–23 | Registration: required username/email/password, validated email, unique fields, salted Argon2 password hash |
| FR-24–27 | Username/password login, revocable JWT-backed database session, logout |
| NFR-12 | 8–128 password characters, at least one letter and one number |
| NFR-14–15 | 60-minute inactivity expiry; 15-minute lockout after 5 consecutive failed logins |
| FR-28–34 | Profile favorite button, duplicate-safe save, owner-scoped list/removal, images, risk labels, profile links, empty state, guest login redirect |
| FR-35–37 | Internal `record_scan` integration function, guest no-op; classification endpoint hookup remains Student 1's task |
| FR-38–43 | Newest-first history, pagination, owner-only details/images, confidence/time, recognized-species links and empty state |

The model's actual classification endpoint is not implemented by this change.
History is not automatically populated until Student 1 calls the integration
function below. No public endpoint lets a browser fabricate classification results.
The existing `low_confidence` database status is presented as “Unrecognized / low
confidence”; no extra status was added to the agreed schema.

## Run locally

Follow `setup.md` for the database and existing frontend. Install the updated
`backend/requirements.txt`. In `backend/.env`, set your usual database settings
and a fresh `JWT_SECRET` generated locally:

```sh
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Paste the generated value into `JWT_SECRET=` in your private `.env`. At least
32 bytes are required. Missing configuration disables account services with a
friendly 503 response; public guest encyclopedia browsing still works.
Never commit the secret. Changing it invalidates existing tokens.

Run `python -m uvicorn main:app --reload` from `backend/`, and `npm run dev` from
`frontend/`. Register a new account, log in, open an animal profile, and save it.
Favorites and history are available in the top navigation. No demo accounts or
fixed passwords are shipped.

`PRIVATE_UPLOAD_DIR` optionally names an absolute private image directory.
Default: `backend/private_uploads/`. It is ignored by Git and must not be exposed
as a static directory by FastAPI or the production reverse proxy.

## Authentication decisions

- Usernames are trimmed and case-sensitive, matching the existing unique column.
  Newly registered email addresses are normalized to lowercase.
- Passwords are Argon2-hashed using pwdlib. Tokens use PyJWT with HS256, a required
  secret, issuer/audience validation, expiration and a random session identifier.
- Every authenticated API call checks the database for revocation and inactivity.
  Browsing the encyclopedia with a token also counts as activity.
- No background heartbeat keeps an unattended session alive. Sessions additionally
  have a 24-hour absolute lifetime; active users must log in again after that cap.
- The React app keeps its bearer token only in memory. Refreshing/closing the page
  requires login again; persistent sign-in and token renewal are not included.
- Logout revokes the current session server-side. Other independently logged-in
  sessions remain valid. If logout cannot reach the server, the app reports failure
  rather than claiming the server session was revoked.
- Errors do not return passwords, database statements or stack traces. Private
  responses and images use `Cache-Control: no-store`. Production must use HTTPS.
- Login failures update under a row lock, and favorite insertion uses the existing
  unique constraint with `ON CONFLICT`, including concurrent requests.

## API

All protected endpoints use `Authorization: Bearer <access_token>`.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | /api/auth/register | `{username, email, password}`; creates account, no automatic login |
| POST | /api/auth/login | `{username, password}`; returns access_token, token_type and user |
| GET | /api/auth/me | Current user's public account fields |
| POST | /api/auth/logout | Revoke current session; 204 |
| GET | /api/favorites | Current user's species records, newest saved first |
| POST | /api/favorites | `{species_id}`; idempotent save |
| DELETE | /api/favorites/{species_id} | Idempotent removal from current user's list; 204 |
| GET | /api/history?limit=50&offset=0 | Newest-first records; limit 1–100 |
| GET | /api/history/{scan_id} | Owner-only scan detail |
| GET | /api/history/{scan_id}/image | Owner-only stored image |

An absent/invalid/expired session returns 401, invalid input 422, duplicate account
409, locked login 429 and unavailable database 503. Missing/other users' scans both
return 404. History JSON contains an authenticated `image_url`, not a storage path.

## Student 1 handoff: save authenticated scans

> Status: integrated in `backend/classification/router.py` (`POST /api/identify`); see
> [integration notes](integration.md). The description below is kept for reference.

Import `optional_user` as a dependency of the future classification endpoint.
It returns the verified user or `None` for a guest; invalid supplied credentials
are rejected. Never accept a user ID, species result or image path from the client
as the authority for a stored result.

After validating the upload and calculating the result:

```python
from authentication.security import optional_user
from scan_history.service import record_scan

# db: the endpoint's SQLAlchemy Session
# user: Depends(optional_user)
# filename: a newly generated UUID filename, e.g. f"{uuid4()}.jpg"
# species_id: looked up by the model label; None for low confidence
# status: "recognized" or "low_confidence"
scan_id = record_scan(
    db,
    user=user,
    image_ref=filename,
    species_id=species_id,
    confidence=confidence,
    status=status,
)
db.commit()
```

The caller validates the image type/size, saves the submitted image under
`PRIVATE_UPLOAD_DIR` using a unique server-generated UUID `.jpg`/`.png` filename,
and removes the newly written file if the database transaction fails. Keep the
original image format consistent with its extension. For guests, avoid persistent
image storage: `record_scan` returns `None` and creates no database row. The function
inserts but does not commit, allowing the caller to control its transaction.

Do not mount private uploads publicly. The frontend fetches protected images with
its Authorization header and displays a short-lived blob URL, revoked on unmount.

## Tests

Use a disposable PostgreSQL database. The test suite creates/drops random schemas
inside it and never uses the application's DB_* settings for test connections.

```sh
python -m pip install -r tests/requirements.txt
export WILDPEDIA_TEST_DATABASE_URL='postgresql+psycopg2://USER:PASSWORD@localhost:5432/wildpedia_test'
python -m pytest tests/user_features -q
```

On PowerShell, set `$env:WILDPEDIA_TEST_DATABASE_URL` instead. Without this explicit
variable the database suite skips. The test account passwords are test-only fixture
values. The test JWT secret is generated at runtime.

Validation on 2026-12-07: 17 tests passed against isolated PostgreSQL 17, including
concurrent login failures/favorite saves, lockout recovery, JWT tampering/expiry,
session activity, logout, owner isolation, private image access/path checks,
transaction rollback, guest no-op, pagination and invalid input. The original schema
and all seed/update scripts ran successfully. Frontend lint and production build pass.

Browser checks passed in Chrome: guest redirect, registration/login, saving from an
animal profile, favorites list/profile link/removal, empty history, and logout.
The 360px mobile registration layout was checked for overflow and visually reviewed.
No browser JavaScript errors were observed.

Security library references: [FastAPI password/JWT guide](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/)
and [PyJWT usage](https://pyjwt.readthedocs.io/en/stable/usage.html).

Synthetic scan records in the temporary test database were also used to verify
protected thumbnails, recognized/low-confidence entries, confidence display and
species-profile navigation in the browser. The populated scan-detail layout was
visually checked at 360px. These fixtures are not shipped as real user history.
