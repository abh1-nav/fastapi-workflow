import asyncio
import copy
from typing import Dict, Any
from app.storage import InMemoryStorage
from app.nodes import NODE_REGISTRY
from app.settings import MAX_STEPS, NODE_TIMEOUT_SECONDS
from pydantic import ValidationError
from app.models import NodeResult

class Engine:
    def __init__(self, storage: InMemoryStorage):
        self.storage = storage

    async def run_once(self, graph_id: str, run_id: str):
        graph = self.storage.get_graph(graph_id)
        run = self.storage.get_run(run_id)
        state = run["state"]
        start = graph.get("start_node") or next(iter(graph["nodes"].keys()))
        current = start
        steps = 0
        self.storage.append_run_log(run_id, f"run started (graph={graph_id})")
        self.storage.set_run_status(run_id, "running")

        while current and steps < MAX_STEPS:
            steps += 1
            node_key = graph["nodes"].get(current)
            if not node_key or node_key not in NODE_REGISTRY:
                self.storage.append_run_log(run_id, f"node function '{node_key}' not found for node '{current}'")
                self.storage.set_run_status(run_id, "failed")
                return
            node_fn = NODE_REGISTRY[node_key]
            self.storage.append_run_log(run_id, f"running node '{current}' -> {node_key}")
            try:
                if asyncio.iscoroutinefunction(node_fn):
                    raw = await asyncio.wait_for(node_fn(state), timeout=NODE_TIMEOUT_SECONDS)
                else:
                    raw = node_fn(state)
                # node returns NodeResult or compatible dict
                if isinstance(raw, NodeResult):
                    nr = raw
                else:
                    try:
                        nr = NodeResult(**(raw or {}))
                    except ValidationError:
                        nr = NodeResult(next=None)
                # persist state snapshot
                self.storage.update_run_state(run_id, state)
                self.storage.append_run_log(run_id, f"node '{current}' finished; next={nr.next}")
                next_node = nr.next if nr.next is not None else graph["edges"].get(current)
            except asyncio.TimeoutError:
                self.storage.append_run_log(run_id, f"node '{current}' timed out")
                self.storage.set_run_status(run_id, "failed")
                return
            except Exception as e:
                self.storage.append_run_log(run_id, f"exception in node '{current}': {e}")
                self.storage.set_run_status(run_id, "failed")
                return

            if next_node is None:
                self.storage.append_run_log(run_id, "workflow finished")
                self.storage.set_run_status(run_id, "succeeded")
                return
            current = next_node

        self.storage.append_run_log(run_id, "max steps reached or loop limit exceeded")
        self.storage.set_run_status(run_id, "failed")
        return
