# Notes App: Backend Architecture on App Engine and Cloud Run

The same Django REST API can be hosted on **Google App Engine** or **Google Cloud Run**. In both cases the React frontend is on **Vercel**, the database is **Neon PostgreSQL**, and GitHub Actions deploys using **OIDC**, so no Google key is stored in GitHub.

## Shared parts

| Part | Job |
|---|---|
| Vercel | Serves the React frontend to the browser |
| Django API | Handles registration, login (app JWT) and notes |
| Neon PostgreSQL | Stores users and notes |
| GitHub Actions | Tests, migrates the database and deploys |
| Workload Identity Federation | Lets GitHub act as a Google service account |

**How a request works**

1. The browser loads the React site from Vercel.
2. React, running in the browser, calls the API over HTTPS.
3. After login, each protected request carries the app's JWT.
4. The API reads and writes data in Neon.

**Two different tokens**

| Token | Issued by | Used for |
|---|---|---|
| App JWT | Your Django API | Identifies a user of the notes app |
| OIDC token | GitHub | Identifies the workflow to Google Cloud |

---

## 1. App Engine

![App Engine architecture and deployment flow](images/app-engine-architecture.jpeg)

### Runtime

- App Engine standard runs Django with gunicorn, configured by `app.yaml`.
- The app runs as `notely-517621@appspot.gserviceaccount.com`.
- Settings and secrets are environment variables from `app.yaml`.
- Region: `asia-south1`.

### Deployment

Workflow: `deploy-backend.yaml`

1. Run the tests.
2. GitHub sends its OIDC token to `github-provider`.
3. The workflow acts as `github-deployer`.
4. Generate `app.yaml` from GitHub secrets and variables.
5. Migrate the Neon database.
6. Run `gcloud app deploy`. Cloud Build builds the new version.
7. Smoke test, and roll back if it fails.

---

## 2. Cloud Run

![Cloud Run architecture and deployment flow](images/cloud-run-architecture.jpeg)

### Runtime

- Cloud Run runs the Django app as a container, configured by `service.yaml`.
- The service is `notes-api`, public at the network level. Django checks the app JWT.
- Secrets are read from Secret Manager when an instance starts.
- Recommended runtime account: `notes-api-runtime`. The original guide uses `cloud-run-deployer` until you change `serviceAccountName`.
- Region: `us-central1`.

### Deployment

Workflow: `deploy-cloud-run.yml`

1. Run the tests.
2. GitHub sends its OIDC token to the `my-repo` provider.
3. The workflow acts as `cloud-run-deployer`.
4. Cloud Build builds the image and pushes it to Artifact Registry (`notes-repo`).
5. Migrate the Neon database.
6. Deploy `service.yaml`. Cloud Run pulls the image.
7. Smoke test, and roll back if it fails.

---

## Comparison

| | App Engine | Cloud Run |
|---|---|---|
| What you deploy | Source code | Container image |
| Config file | `app.yaml` | `service.yaml` |
| Image storage | Managed for you | Artifact Registry |
| Secrets | Environment variables in `app.yaml` | Secret Manager |
| Deployer account | `github-deployer` | `cloud-run-deployer` |
| Runtime account | `@appspot` | `notes-api-runtime` (recommended) |
| Scales to zero | Yes | Yes |

Use one backend at a time: point the frontend's `VITE_API_URL` at it, and disable the other deploy workflow.