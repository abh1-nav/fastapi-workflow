from fastapi import FastAPI, HTTPException, BackgroundTasks
from app.models import GraphSpec, GraphCreateResponse, GraphRunRequest, GraphRunResponse
from app.storage import InMemoryStorage
from app.engine import Engine

app = FastAPI(title="Minimal Workflow Engine")
storage = InMemoryStorage()
engine = Engine(storage=storage)

@app.post("/graph/create", response_model=GraphCreateResponse)
async def create_graph(spec: GraphSpec):
    # Validate that node keys exist (validation is loose: we only store the mapping)
    graph_payload = spec.dict()
    if not graph_payload.get("nodes"):
        raise HTTPException(status_code=400, detail="must provide nodes mapping")
    # store
    gid = storage.create_graph(graph_payload)
    return {"graph_id": gid}

@app.get("/graph/list")
async def list_graphs():
    graphs = storage.list_graphs()
    return {"graphs": {gid: {"nodes": g.get("nodes"), "start_node": g.get("start_node")} for gid, g in graphs.items()}}

@app.post("/graph/run", response_model=GraphRunResponse)
async def run_graph(req: GraphRunRequest, background_tasks: BackgroundTasks):
    if req.graph_id not in storage.graphs:
        raise HTTPException(status_code=404, detail="graph_id not found")
    run_id = storage.create_run(req.graph_id, req.initial_state)
    # set defaults if missing
    state = storage.get_run(run_id)["state"]
    state.setdefault("complexity_threshold", 5)
    state.setdefault("quality_threshold", 80)
    storage.update_run_state(run_id, state)
    if req.async_run:
        background_tasks.add_task(engine.run_once, req.graph_id, run_id)
        return {"run_id": run_id, "state": storage.get_run(run_id)["state"], "log": storage.get_run(run_id)["log"]}
    else:
        # synchronous run
        import asyncio
        await engine.run_once(req.graph_id, run_id)
        run_snapshot = storage.get_run_snapshot(run_id)
        return {"run_id": run_id, "state": run_snapshot["state"], "log": run_snapshot["log"]}

@app.get("/graph/state/{run_id}")
async def get_state(run_id: str):
    if run_id not in storage.runs:
        raise HTTPException(status_code=404, detail="run_id not found")
    return storage.get_run_snapshot(run_id)
