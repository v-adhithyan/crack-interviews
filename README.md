# Crack Interviews (Hackerleap)

[![Django tests](https://github.com/v-adhithyan/crack-interviews/actions/workflows/django-ci.yml/badge.svg)](https://github.com/v-adhithyan/crack-interviews/actions/workflows/django-ci.yml)
[![Deploy backend to PythonAnywhere](https://github.com/v-adhithyan/crack-interviews/actions/workflows/deploy-backend-pythonanywhere.yml/badge.svg)](https://github.com/v-adhithyan/crack-interviews/actions/workflows/deploy-backend-pythonanywhere.yml)
[![Vercel deployment](https://img.shields.io/github/deployments/v-adhithyan/crack-interviews/Production?label=vercel&logo=vercel)](https://github.com/v-adhithyan/crack-interviews/deployments/Production)

A personal HackerRank/LeetCode-style practice platform built with Django and Next.js.

Demo link is in this linkedin post: [Click to watch demo](https://www.linkedin.com/posts/adhithyan-vijayakumar-7bb10b69_opensource-interviewprep-softwareengineering-ugcPost-7494616881795047424-MwQs/?utm_source=share&utm_medium=member_desktop&rcm=ACoAAA5uqr8B3997AbIoPlIgQIwIbYSNwISTABA)

See [the architecture overview](docs/architecture.md) for system, AI, request-flow,
and deployment diagrams.

## How an idea becomes a pull request

Imagine you want a hint button. Open an issue and tell us who needs it, what
the button should do, and how you'll know it works. GitHub Actions uses AI
to help turn that issue into a tested change a person can review.

1. **Tell the AI what to build.** An approved contributor adds `ai-ready`
   to start triage. If the AI has questions, it posts them and adds
   `ai-awaiting-clarification`. Reply on the issue so triage can run again.
   Once the details are clear, the workflow posts a “Requirements clear”
   comment and adds `ai-ready-to-implement`.
2. **See the design first when it needs review.** Ask an approved contributor
   to add `mockup-gen` before implementation starts. The workflow posts a
   PNG on the issue and adds `mockup-review-required`. If the button needs
   to move, leave feedback and ask for `mockup-regen` to get a new PNG.
   Regeneration resets approval. The issue creator adds `mockup-approved`
   after checking the latest image. Issues that enter design review need
   both clear requirements and current mockup approval before coding starts.
3. **Build it and open a pull request.** Codex works on `ai/issue-<number>`,
   runs the relevant checks, and opens a pull request (PR) for a human to
   review. If a pushed branch already has the changes but has no PR, an
   approved contributor can request one with `ai-create-pr` (the default
   label, configurable via `AI_CREATE_PR_LABEL`).
4. **Review it together.** Leave feedback on the PR. An approved contributor
   can add `ai-address-review` to the PR to have Codex address the feedback
   on the same branch and rerun checks. People review and decide when to
   merge. The AI worker never merges or deploys.

The repository's `AI_ALLOWED_USERS` setting lists who can use or approve
AI automation. If you aren't listed, you can still open an issue and ask
a maintainer to help start it. See the [AI workflow rules](.github/AI_SDLC.md)
for maintainer setup and the [contributor instructions](AGENTS.md) for checks.

To contribute code, use the [local setup](#running-locally) or
[Docker setup](#run-with-docker). For backend changes, run
`python manage.py check`, `python manage.py makemigrations --check --dry-run`,
and the relevant Django tests from `backend`. For frontend changes, run
`npm run lint` and `npm run build` from `frontend`. Include test results in
your PR and link the issue it closes.

## Stack

- Backend: Django, Django REST Framework, SQLite
- Frontend: Next.js, TypeScript, Tailwind CSS, Monaco Editor
- Runtime: Java 17 submissions by default, with Python 3 still available

## Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Admin: http://localhost:8000/admin/

API health: http://localhost:8000/api/health/

## Frontend

```bash
cd frontend
npm install
npm run dev
```

App: http://localhost:3000

## Running Locally

From a fresh checkout, start the backend first:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_sample
python manage.py createsuperuser
python manage.py runserver
```

Then open a second terminal at the repository root and start the frontend:

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Open:

- Frontend: http://localhost:3000
- Django admin: http://localhost:8000/admin/
- API health check: http://localhost:8000/api/health/

Use Django admin to create questions, add test cases manually, import test cases from CSV, and mark questions active or inactive.

## Run with Docker

### Prerequisites

Install Docker Desktop, or Docker Engine with the Compose plugin. Verify the
installation with `docker --version` and `docker compose version`.

### Quick start

From the repository root, start MySQL, the Django API, the Django-Q worker, and the
Next.js frontend:

```bash
docker compose up --build
```

To run in the background instead, use:

```bash
docker compose up --build --detach
docker compose logs --follow
```

Open the frontend at http://localhost:3000 and Django admin at
http://localhost:8000/admin/. The API health check is available at
http://localhost:8000/api/health/. Database migrations and static-file collection
run automatically when the backend starts. Some endpoints require login. So create a superuser using the below command for login purpose.
Set your chatgpt api key in compose.yaml to directly interact with
chatgpt.

### Initial setup

Create an administrator:

```bash
docker compose exec backend python manage.py createsuperuser
```

Optionally load the sample coding questions:

```bash
docker compose exec backend python manage.py seed_sample
```

### Environment configuration

The checked-in defaults are intended for local development and do not require an
OpenAI API key. To override them:

```bash
cp .env.example .env
```

Edit `.env`, then rebuild with `docker compose up --build`. Keep
`HACKERLEAP_AI_MODE=manual` when AI-backed features are not needed. Never commit an
API key; store `OPENAI_API_KEY` only in the ignored `.env` file or your deployment
platform's secret manager.

### Common commands

```bash
# Show service status
docker compose ps

# Follow one service's logs
docker compose logs --follow backend

# Run the Django test suite
docker compose exec backend python manage.py test

# Stop and remove containers while preserving data
docker compose down

# Delete containers, the MySQL database, and uploaded media
docker compose down --volumes
```

MySQL data and uploaded media are stored in named Docker volumes and survive a
normal `docker compose down`.

`python manage.py test` automatically uses test settings and a subprocess runner
so unit tests do not need Docker or start a container for every test case. This
test-only runner is for trusted fixtures; it is never selected by production
settings. To run the Docker isolation integration tests explicitly, use
`python manage.py test --settings=config.settings.dev apps.core.test_sandbox`
with Docker available.

Full coding submissions are queued through Django-Q and return HTTP `202` with
the new submission ID. The submission detail endpoint reports `pending` or
`processing` while a worker evaluates tests, then exposes the completed results.

### Public deployment

For a public deployment, change every URL/host setting in `.env` to the real HTTPS
domains. `NEXT_PUBLIC_API_BASE_URL` is embedded during the frontend image build, so
rebuild the frontend after changing it. Replace the development Django and MySQL
secrets before deploying.

Submissions run in a fresh disposable Docker container. The sandbox disables
network access, runs as an unprivileged user with no Linux capabilities, confines
writable temporary storage to size-limited memory-backed filesystems, and limits
memory, CPU, processes, and execution time. Java compilation also happens inside
the sandbox.

For Docker Compose development, run `docker compose up --build`; Compose builds
the `crack-interviews-code-runner:local` image and gives the backend access to the
local Docker socket so it can create one container per test case. **The Docker
socket grants the backend broad control of the host Docker daemon.** Treat this
as a local development arrangement and do not expose it as the production
security boundary. Compose adds the socket's group to the unprivileged backend
user (`DOCKER_SOCKET_GID`, default `0` for Docker Desktop). On Linux, set
`DOCKER_SOCKET_GID` in `.env` to the group ID that owns `/var/run/docker.sock`.
Untrusted submissions can still target kernel or container runtime
vulnerabilities; production needs a separately permissioned sandbox service
with an appropriate isolation runtime.

When running Django directly on the host, build the runner image first with
`docker build -f docker/code-runner.Dockerfile -t crack-interviews-code-runner:local .`
and install backend requirements. The runner limits can be adjusted with
`CODE_TIMEOUT_SECONDS`, `CODE_MEMORY_LIMIT`, `CODE_CPU_LIMIT`, and
`CODE_PROCESS_LIMIT`.

## Test Case CSV Format

Upload test cases from a question's Django admin detail page using this header:

```csv
name,stdin,expected_output,is_sample,is_hidden,order
Sample 1,"1 2","3",true,false,1
Hidden 1,"5 9","14",false,true,2
```

## Java Runtime

The practice runner targets Java 17. That is the pragmatic baseline for Java interview prep: it is a long-term support release, commonly accepted by coding platforms, and avoids relying on newer language features that may not exist in an interview environment.

Java submissions are compiled with `javac --release 17` and then run once per test case. Code should include a class with a `main` method. `public class Main` is the recommended shape, though the runner will also detect another public class name such as `Solution`.

You can override local executables and limits in the backend environment:

```bash
JAVA_EXECUTABLE=java
JAVAC_EXECUTABLE=javac
JAVA_RELEASE=17
COMPILE_TIMEOUT_SECONDS=8
CODE_TIMEOUT_SECONDS=2
```

## License

This project is licensed under the [MIT License](LICENSE).


## Always on task in pythonanywhere

```/home/hackerleap/.virtualenvs/hackerleap.pythonanywhere.com/bin/python /home/hackerleap/hackerleap.pythonanywhere.com/backend/manage.py qcluster```

## Draft programming questions from Codex

The local MCP server reads the question-generation prompt and calls Django over
HTTPS. It validates the import format and slug availability, then saves the
question and test cases as an inactive draft for review in Django admin.

After deploying the Django changes, set `QUESTION_DRAFT_TOKEN_SHA256` in the
backend environment and reload the backend. Store the matching random token in
macOS Keychain as a generic password with service
`crack-interviews-question-drafts` and account `https://www.hackerleap.com`.
If the Keychain entry already exists, print only the digest for backend setup:

```sh
/usr/bin/security find-generic-password -s crack-interviews-question-drafts \
  -a https://www.hackerleap.com -w | tr -d '\n' | shasum -a 256
```

Use the 64-character hex value from the first column. Keep the original token
in Keychain. The draft API is disabled when the digest is unset.

From the repository root, register the bridge on the Mac:

```sh
codex mcp add crack-interviews-drafts \
  --env CRACK_INTERVIEWS_ORIGIN=https://www.hackerleap.com \
  -- "$(command -v uv)" run --python 3.14 --script "$PWD/tools/question_draft_mcp.py"
```

Restart the desktop client and ask it to create a programming question, validate
it, and save it as a draft with `crack-interviews-drafts`. Open the admin link
returned by the tool to review the question and test cases before publishing.
