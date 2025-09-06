import uuid, os, json, time
from app.state import Plans, Runs
from app.azure_dynamic_agent import AzureServicesAgent
from app.executor import Executor
from app.sanitizer import sanitize_or_raise

class Orchestrator:
    def __init__(self):
        self.azure = AzureServicesAgent()
        self.executor = Executor()

    def create_plan(self, message: str):
        # 1) Dynamic codegen from NL message
        code, summary = self.azure.generate_code(message)

        # 2) Sanitize code for safety
        sanitize_or_raise(code)

        # 3) Save plan
        plan_id = str(uuid.uuid4())
        plan = {
            "id": plan_id,
            "status": "pending_validation",
            "summary": summary,
            "code": code,
            "created_at": time.time(),
        }
        Plans.save(plan)
        return plan

    def execute_plan(self, plan_id: str):
        plan = Plans.get(plan_id)
        if not plan:
            raise ValueError("plan not found")
        # 4) Execute in controlled runner
        run = self.executor.run(plan)
        Runs.save(run)
        # Optionally delete plan after execution
        return run
