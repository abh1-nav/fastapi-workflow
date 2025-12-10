import copy
import uuid
from typing import Dict, Any, Optional

class InMemoryStorage:
    def __init__(self):
        self.graphs: Dict[str, dict] = {}
        self.runs: Dict[str, dict] = {}

    def create_graph(self, spec: dict) -> str:
        gid = str(uuid.uuid4())
        self.graphs[gid] = spec
        return gid

    def get_graph(self, gid: str) -> dict:
        return self.graphs[gid]

    def list_graphs(self) -> Dict[str, dict]:
        return self.graphs

    def create_run(self, graph_id: str, initial_state: dict) -> str:
        rid = str(uuid.uuid4())
        self.runs[rid] = {
            "graph_id": graph_id,
            "state": copy.deepcopy(initial_state),
            "log": [],
            "status": "pending"
        }
        return rid

    def update_run_state(self, run_id: str, state: dict):
        self.runs[run_id]["state"] = copy.deepcopy(state)

    def append_run_log(self, run_id: str, entry: str):
        self.runs[run_id]["log"].append(entry)

    def set_run_status(self, run_id: str, status: str):
        self.runs[run_id]["status"] = status

    def get_run(self, run_id: str) -> dict:
        return self.runs[run_id]

    def get_run_snapshot(self, run_id: str) -> dict:
        return self.runs[run_id].copy()
