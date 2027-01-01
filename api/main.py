import asyncio
import json
import logging

from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from services.investigation_service import (
    run_investigation
)

from storage.investigation_store import (
    list_investigations,
    get_investigation,
    record_decision
)

from evaluation.evaluate_investigation import (
    evaluate_investigation
)


BASE_DIR = Path(__file__).resolve().parents[1]

logger = logging.getLogger(__name__)

investigation_lock = asyncio.Lock()


app = FastAPI(
    title="DataSentinel AI",
    description="Multi-agent DataOps investigation platform",
    version="1.0.0"
)


# Allow the React frontend to communicate with FastAPI

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"]
)


# ==================================================
# REQUEST MODELS
# ==================================================

class InvestigationRequest(BaseModel):

    incident_id: Literal["INC001"] = "INC001"

    question: str = Field(
        min_length=1,
        max_length=2000
    )

    use_a2a: bool = True


class ReviewRequest(BaseModel):

    decision: Literal["approved", "rejected"]

    reviewer: str = Field(
        min_length=1,
        max_length=100
    )

    comment: str = Field(
        default="",
        max_length=2000
    )


# ==================================================
# HEALTH CHECK
# ==================================================

@app.get("/health")
def health():

    return {
        "status": "ok",
        "service": "DataSentinel AI"
    }


@app.get("/incidents")
def incidents():

    return [
        {
            "incident_id": "INC001",
            "title": "Payment data quality incident"
        }
    ]


# ==================================================
# INVESTIGATION ENDPOINTS
# ==================================================

@app.post("/investigations", status_code=201)
async def create_investigation(
    request: InvestigationRequest
):

    if not request.question.strip():

        raise HTTPException(
            status_code=422,
            detail="Question is required"
        )

    if investigation_lock.locked():

        raise HTTPException(
            status_code=409,
            detail="An investigation is already running"
        )

    try:

        async with investigation_lock:

            return await run_investigation(
                question=request.question,
                incident_id=request.incident_id,
                use_a2a=request.use_a2a
            )

    except Exception:

        logger.exception("Investigation failed")

        raise HTTPException(
            status_code=500,
            detail="Investigation execution failed"
        )


@app.get("/investigations")
def investigation_history():

    return list_investigations()


@app.get("/investigations/{run_id}")
def investigation_details(run_id: str):

    try:

        return get_investigation(run_id)

    except KeyError:

        raise HTTPException(
            status_code=404,
            detail="Investigation not found"
        )


# ==================================================
# HUMAN-IN-THE-LOOP
# ==================================================

@app.post("/investigations/{run_id}/review")
def review_investigation(
    run_id: str,
    request: ReviewRequest
):

    if not request.reviewer.strip():

        raise HTTPException(
            status_code=422,
            detail="Reviewer is required"
        )

    try:

        get_investigation(run_id)

        return record_decision(
            run_id=run_id,
            decision=request.decision,
            reviewer=request.reviewer,
            comment=request.comment
        )

    except KeyError:

        raise HTTPException(
            status_code=404,
            detail="Investigation not found"
        )

    except ValueError as exc:

        raise HTTPException(
            status_code=409,
            detail=str(exc)
        )


# ==================================================
# EVALUATION
# ==================================================

@app.get("/investigations/{run_id}/evaluation")
def investigation_evaluation(run_id: str):

    try:

        investigation = get_investigation(run_id)

    except KeyError:

        raise HTTPException(
            status_code=404,
            detail="Investigation not found"
        )

    state = investigation["state"]

    if state["incident_id"] != "INC001":

        raise HTTPException(
            status_code=400,
            detail="Unsupported evaluation incident"
        )

    ground_truth_path = (
        BASE_DIR / "data" / "evaluation" / "INC001.json"
    )

    if not ground_truth_path.exists():

        raise HTTPException(
            status_code=404,
            detail="Evaluation ground truth not found"
        )

    ground_truth = json.loads(
        ground_truth_path.read_text(
            encoding="utf-8-sig"
        )
    )

    return evaluate_investigation(
        state,
        ground_truth
    )