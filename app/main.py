from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.inngest_functions import inngest

app = FastAPI(title="Background Job Report API")

reports = {}


class ReportRequest(BaseModel):
    topic: str | None = None


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/reports", status_code=202)
async def create_report(request: ReportRequest):
    if not request.topic or not request.topic.strip():
        raise HTTPException(status_code=400, detail="topic is required")

    report_id = str(uuid4())

    reports[report_id] = {
        "id": report_id,
        "topic": request.topic,
        "status": "pending",
    }

    await inngest.send(
        inngest.Event(
            name="report/requested",
            data={
                "id": report_id,
                "topic": request.topic,
            },
        )
    )

    return {
        "id": report_id,
        "status": "pending",
    }


@app.get("/reports/{report_id}")
async def get_report(report_id: str):
    report = reports.get(report_id)

    if report is None:
        raise HTTPException(
            status_code=404,
            detail="report not found",
        )

    return report