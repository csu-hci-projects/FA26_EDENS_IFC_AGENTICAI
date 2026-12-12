# PI/mentor demo: Render + Neon

Prepared demo address: `https://ifc-demo.reeseedens.dev`.
The repository is prepared for deployment; adding these files does not create
cloud resources, publish the app, or change DNS.

Render hosts the existing frontend and Python API together. Neon stores session
state in PostgreSQL. The existing Vercel site can keep using `reeseedens.dev`.
The browser never connects directly to Neon or receives database credentials.

## 1. Create a demo database in Neon

Create a Neon project dedicated to demonstration data. Choose a region near
the Render service. Copy its pooled PostgreSQL connection URL from **Connect**;
retain `sslmode=require` and any additional connection parameters Neon supplies.
Use that URL as Render's `DATABASE_URL` secret. Do not paste it into source code,
this document, a screenshot, or a chat message.

The app creates a `sessions` table on first startup. Each record preserves the
session's materials, assignment, order, responses, interactions, and scoring.
PostgreSQL transaction locks serialize assignment and session updates across
workers. Writes commit before the API reports success. Demo records are tagged
with `deployment_mode: demo` even when using selected CVE materials.

Consent timestamps are stored in a separate `consent_records` table in the same
database. Each consent record links to the session by its internal ID and
contains no participant code or responses. On startup, the app moves existing
consent timestamps out of session records. Session exports omit consent
timestamps, and deleting a session also deletes its consent record.

Existing local SQLite results are not uploaded or migrated automatically.

## 2. Create the Render service

Push the reviewed changes to the GitHub repository, then create a Render
**Blueprint** connected to that repository and the branch containing
`render.yaml`. The configuration uses a free Python web service for this demo:

- Build: `pip install -r requirements.txt`
- Start: `gunicorn backend.wsgi:application --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 60`
- Health check: `/healthz` (checks database connectivity)

Render prompts for `DATABASE_URL`. The Blueprint generates
`RESEARCH_ACCESS_KEY` and sets the remaining environment values below.
Keep that key in a password manager; it unlocks scored session exports.
Do not distribute it to participants. The hosted annotation-library routes
(`/research` and `/api/research`) are disabled.

| Setting | Initial demo value |
| --- | --- |
| `APP_MODE` | `demo` |
| `STUDY_MATERIALS` | `demo` |
| `PUBLIC_ORIGIN` | `https://ifc-demo.reeseedens.dev` |
| `DATABASE_URL` | Secret Neon demo connection URL, with TLS required |
| `RESEARCH_ACCESS_KEY` | Generated secret of at least 32 characters |

The service also permits its own `RENDER_EXTERNAL_URL`, supplied by Render,
so the generated HTTPS address works before custom-domain setup. Only these
configured origins may make browser POST requests. Origin checks are not
participant authentication; this demo is accessible to people with its URL.
Session IDs act as secret access tokens and should not be shared.

First open the generated Render HTTPS URL. The sidebar shows server storage,
and the opening screen offers **Demo mode** and **Experiment mode**.
Demo mode records nothing; experiment sessions on an `APP_MODE=demo` deployment
are labeled **EXPERIMENT · REHEARSAL** and excluded from participant analysis.
The initial
materials are synthetic and require no upload of private files.

Free Render instances spin down after inactivity, so open the URL before a
scheduled demonstration and allow time for startup.

## 3. Optionally use your selected CVEs for the mentor demo

To demonstrate the actual authored scenarios, add a Render **Secret File**
named `selected_cases.json`, containing the existing local file
`data/private/selected_cases.json`. Set:

- `STUDY_MATERIALS=selected`
- `STUDY_MATERIALS_PATH=/etc/secrets/selected_cases.json`
- Keep `APP_MODE=demo` and the dedicated demo database.

Redeploy after adding the secret file and settings. Selected mode fails on a
missing or invalid file instead of silently using synthetic cases. Do not
upload the annotation library, original workbooks, local research access key,
or local results. Private files remain excluded from Git.

## 4. Connect the subdomain

1. In Render's service settings, add the custom domain
   `ifc-demo.reeseedens.dev`.
2. Check who manages authoritative DNS for `reeseedens.dev`. Hosting the main
   site on Vercel does not by itself establish that Vercel manages DNS.
3. If the domain uses Vercel nameservers, open Vercel's domain DNS settings.
   Otherwise use the authoritative DNS provider's dashboard.
4. Add the CNAME record Render requests: name `ifc-demo`, target the service's
   assigned `*.onrender.com` hostname. Use the exact target shown by Render.
5. Verify the domain in Render and wait for its HTTPS certificate. Test the
   HTTPS address before sending it to your PI and mentor.

Leave existing root, `www`, and mail records in place. This subdomain is served
by Render and does not need to be assigned to a Vercel application project.

## 5. Verify the hosted demonstration

Use a laptop and a phone to start separate demo sessions.
Complete a T1 and T2 session, including practice, six trials, questionnaires,
workload, and final feedback. Confirm that:

- The app automatically assigns a different participant code to each session.
- A refresh returns to the opening screen without offering a saved session.
- A server redeploy preserves saved responses.
- Scoring and answer keys remain absent from participant API responses.
- Export fails without the researcher key and succeeds after completion with it.
- The exported session has `deployment_mode: demo`, six scored trials, and
  the expected condition/version and interaction records.
- Concurrent session starts preserve version balancing; failed saves display
  an error and do not advance the participant.

Participants should keep the study tab open until they finish.

Local verification:

```sh
python3 -m unittest discover -s backend/tests -v
node --check frontend/app.js
node --check frontend/research.js
```

The CI workflow supplies PostgreSQL and runs the integration tests, including
concurrent assignment, concurrent events, rollback, and persistence. Locally,
those two integration tests skip unless `TEST_DATABASE_URL` points to a
disposable PostgreSQL database and hosting dependencies are installed. They
create and remove isolated test schemas; never supply participant credentials.

## Later: participant deployment

For typed signatures stored separately from study sessions, see
[Signed consent for the class study](signed-consent.md).

Create a separate service and a fresh database, with its own researcher key
and an address such as `study.reeseedens.dev`. Use selected materials and
`APP_MODE=study`; synthetic materials are refused in this mode. Keep demo data
separate. The mode flag does not constitute readiness approval for recruitment.

Before recruitment, verify the hosted end-to-end procedure with your PI,
confirm the consent and data-retention procedure for the actual collection
location, test result export and restoration from backup, and choose hosting
that stays available during sessions. Add participant invitation controls if
the study should be restricted to recruited participants. Freeze the material
release and avoid deploying changes while participants are active.

## Provider references

- [Neon Python connections](https://neon.com/docs/guides/python)
- [Render web services](https://render.com/docs/web-services)
- [Render Blueprint reference](https://render.com/docs/blueprint-spec)
- [Render secret files](https://render.com/docs/configure-environment-variables)
- [Render free instance behavior](https://render.com/docs/free)
- [Render custom domains](https://render.com/docs/custom-domains)
- [Vercel subdomains pointing to external services](https://vercel.com/kb/guide/pointing-subdomains-to-external-services)

## Two-mode walkthrough

Follow [prototype modes](prototype-modes.md) to show feature exploration, then
complete the participant workflow and unlock the final log. `APP_MODE` remains
a deployment/data designation, distinct from the opening UI mode selector.
Use a dedicated demo database for demonstrations, including selected materials.
The researcher key also unlocks aggregate recruitment counts at `/api/recruitment`.
The participant study target is 24 completions: 12 in each condition and three
in each version within each condition. Counts are filtered by design release
and deployment mode. A one-time T2 catch-up phase brings its included active and
completed count up to T1, then the app resumes random assignment among available
conditions. Catch-up status persists across restarts. The app
reserves the spot until the session completes, withdraws, or reaches 90 minutes
without recorded activity.
