import os, uuid
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from app.orchestrator import Orchestrator
from app.state import Plans, Runs

load_dotenv()

app = FastAPI(title="Agentic Azure (Managed Identity)")

orch = Orchestrator()

class PlanRequest(BaseModel):
    message: str

class ApproveRequest(BaseModel):
    plan_id: str
    approve: bool = True

@app.post("/agent/plan")
def plan(req: PlanRequest):
    plan = orch.create_plan(req.message)
    return {"status": "pending_validation", "plan": plan}

@app.post("/agent/approve")
def approve(req: ApproveRequest):
    plan = Plans.get(req.plan_id)
    if not plan:
        raise HTTPException(404, "plan not found")
    if not req.approve:
        Plans.delete(req.plan_id)
        return {"status":"rejected","plan_id":req.plan_id}
    run = orch.execute_plan(plan["id"])
    return {"status": run["status"], "run": run}

@app.get("/runs/{run_id}")
def get_run(run_id: str):
    run = Runs.get(run_id)
    if not run:
        raise HTTPException(404, "run not found")
    return run
