# Assignment 7 — Your First Background Job

A small FastAPI API demonstrating background jobs, status polling, retries, and cron scheduling with Inngest.

## Assignment

The API accepts a report request immediately with HTTP `202 Accepted`. The slow report generation happens in an Inngest background function. A status endpoint lets the client check whether the report is still pending or is done.

The project also contains a cron-triggered heartbeat function that runs every minute and reports the number of pending, done, and failed reports.

## Tech Stack

- Python 3.10+
- FastAPI
- Inngest
- Uvicorn
- Git / GitHub

## Project Structure

```text
background-job/
├── app/
│   ├── __init__.py
│   ├── main.py
│   └── inngest_functions.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the API

```bash
uvicorn app.main:app --reload --port 8000
```

The API is available at:

```text
http://localhost:8000
```

Health check:

```bash
curl -i http://localhost:8000/health
```

Expected:

```json
{"status":"ok"}
```

## Run Inngest Dev Server

Open a second terminal and run:

```bash
npx inngest-cli@latest dev -u http://localhost:8000/api/inngest
```

Open the dashboard:

```text
http://localhost:8288
```

## Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/reports` | Accept a report request and return immediately |
| GET | `/reports/{id}` | Check report status |

## Inngest Functions

| Function | Trigger | Purpose |
|---|---|---|
| `say-hello` | `test/hello` event | Demonstrates a background function with a 5-second sleep |
| `make-report` | `report/requested` event | Performs the 8-second report work and builds the result |
| `heartbeat` | `* * * * *` cron | Reports pending, done and failed report counts |

## Stage 0 — Hello Server

`GET /health` returns HTTP 200 and:

```json
{"status":"ok"}
```

## Stage 1 — Inngest Connected

The `say-hello` function is connected to Inngest and sleeps for 5 seconds before returning:

```text
Hello from the background!
```

The run can be observed in the Inngest dashboard.

## Stage 2 — 202 + Background Job + Status Endpoint

Create a report:

```bash
curl -i -X POST http://localhost:8000/reports -H "Content-Type: application/json" -d "{\"topic\":\"cats\"}"
```

Expected response:

```text
HTTP/1.1 202 Accepted
```

```json
{
  "id": "YOUR_REPORT_ID",
  "status": "pending"
}
```

Immediately poll:

```bash
curl http://localhost:8000/reports/YOUR_REPORT_ID
```

Expected first state:

```json
{
  "id": "YOUR_REPORT_ID",
  "topic": "cats",
  "status": "pending"
}
```

After about 10 seconds:

```json
{
  "id": "YOUR_REPORT_ID",
  "topic": "cats",
  "status": "done",
  "result": "Report generated successfully for topic: cats"
}
```

This demonstrates eventual consistency: the request is accepted first and the result becomes available later.

## Stage 3 — Retries and Validation

The `make-report` function has `retries=2`.

Send:

```bash
curl -i -X POST http://localhost:8000/reports -H "Content-Type: application/json" -d "{\"topic\":\"fail\"}"
```

The build step intentionally raises:

```text
The report oven is broken!
```

With two configured retries, the dashboard should show:

1. Attempt 1 — Failed
2. Attempt 2 — Failed
3. Attempt 3 — Failed

The final run is Failed.

### Missing topic

```bash
curl -i -X POST http://localhost:8000/reports -H "Content-Type: application/json" -d "{}"
```

Expected:

```text
HTTP/1.1 400 Bad Request
```

A bad input should be rejected immediately rather than retried; retries are useful for temporary failures, not invalid requests.

## Stage 4 — Cron Heartbeat

The heartbeat function uses:

```text
* * * * *
```

This means every minute.

The function prints one summary line:

```text
Heartbeat summary: pending=0, done=1, failed=0
```

Watch the Inngest dashboard for at least two runs approximately one minute apart.

### Cron answers

Every day at 08:00:

```text
Every day at 08:00:
0 8 * * *

Every Sunday at 22:00:
0 22 * * 0
```

## Stage 5 — Publish

The repository should be public on GitHub.

The final repository should contain the source code, README, and evidence screenshots.

## Required Proof

Add your real screenshots here after running the project:

### 202 response + polling

```text
[ADD SCREENSHOT HERE]
```

### Inngest dashboard

```text
[ADD SCREENSHOT HERE]
```

The dashboard screenshot should show the functions/runs required by the assignment, including a completed report, a failed report with retries, and heartbeat cron runs.

## Git Commit History

The assignment requires at least six meaningful commits:

```text
Stage 0: hello server
Stage 1: Inngest connected, first function runs
Stage 2: 202 + background job + status endpoint
Stage 3: retries seen, bad input rejected
Stage 4: cron heartbeat
Stage 5: publish and docs
```

## Optional Extras

Possible extensions include:

- `GET /reports`
- Write completed reports to an `outbox/` directory
- Cleanup cron
- Custom cron schedule
- Restart/durability experiment
- Idempotency
- Concurrency limit

These are not required for the core submission.

## Bonus Stage — AI vs Me

The assignment's bonus asks for a separate AI-generated version in an `ai-version/` folder or branch.

The hand-built submission remains the main implementation.

For the bonus, document:

1. The prompt given to the AI.
2. What the AI did better.
3. What the AI got wrong or ignored.
4. What the prompt failed to specify.
5. At least three concrete differences.
6. What changed after improving the prompt.

## Submission Checklist

- [ ] Public GitHub repository
- [ ] At least 6 meaningful commits
- [ ] FastAPI `/health`
- [ ] Inngest connected
- [ ] `say-hello` function
- [ ] `POST /reports` returns 202
- [ ] Background report job
- [ ] 8-second slow step
- [ ] `build-report` step
- [ ] `GET /reports/{id}`
- [ ] Unknown ID returns 404
- [ ] Missing topic returns 400
- [ ] `fail` topic demonstrates 3 attempts
- [ ] Heartbeat cron runs every minute
- [ ] README contains run commands
- [ ] README contains endpoint/function tables
- [ ] README contains 202 → pending → done proof
- [ ] README contains Stage 3 and Stage 4 explanations
- [ ] Dashboard screenshot added
