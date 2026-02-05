from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI
from agents.planner import planner
from agents.executor import executor
from agents.verifier import verifier
from pydantic import BaseModel

app = FastAPI()

class TaskRequest(BaseModel):
    task: str

@app.get("/")
def read_root():
    return {
        "message": "AI Operations Assistant is running!",
        "usage": "Send a POST request to /run with a JSON body: {'task': 'your task here'}",
        "docs": "Visit /docs for Swagger UI"
    }

@app.post("/run")
def run_task(request: TaskRequest):
    # Planner
    plan_response = planner.run(request.task)
    plan = plan_response.content if hasattr(plan_response, 'content') else plan_response

    # Executor
    # We use the parallel execution helper
    from agents.executor import execute_parallel
    execution_results = execute_parallel(plan)
    
    # Convert execution results to string for the verifier
    execution_str = str(execution_results)

    # Verifier
    final_output_response = verifier.run(execution_str)
    final_output = final_output_response.content if hasattr(final_output_response, 'content') else final_output_response

    return {
        "plan": plan,
        "execution": execution_results,
        "final_answer": final_output
    }
