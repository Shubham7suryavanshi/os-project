from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from main import run_simulation

app = FastAPI()

# Allow CORS for the Vite React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Since it's a local app
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SimulationRequest(BaseModel):
    workload_type: str = "mixed"
    processes: int = 6

def log_to_dict(log):
    return {
        "start_time": log.start_time,
        "end_time": log.end_time,
        "pid": log.pid,
        "duration": log.duration,
        "quantum_used": log.quantum_used
    }

def process_to_dict(p):
    return {
        "pid": p.pid,
        "arrival_time": p.arrival_time,
        "burst_time": p.burst_time,
        "completion_time": p.completion_time,
        "waiting_time": p.waiting_time,
        "turnaround_time": p.turnaround_time,
    }

@app.post("/api/simulate")
def simulate(request: SimulationRequest):
    # This runs the 3 simulations: Classic Small, Classic Large, Adaptive
    results = run_simulation(request.workload_type, request.processes)
    
    # We serialize the python objects into dicts so FastAPI can return JSON
    response_payload = []
    
    for res in results:
        response_payload.append({
            "type": res["type"],
            "avg_wt": res["avg_wt"],
            "avg_tat": res["avg_tat"],
            "context_switches": res["context_switches"],
            "processes": [process_to_dict(p) for p in res["processes"]],
            # To ensure the gantt chart can be drawn, we pass the logs
            "logs": [log_to_dict(log) for log in res["logs"]]
        })
        
    return {"results": response_payload}
