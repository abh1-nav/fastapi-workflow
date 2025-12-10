from typing import Optional, Dict, Any
from pydantic import BaseModel

class GraphSpec(BaseModel):
    nodes: Dict[str, str]        # node_name -> node_function_key
    edges: Dict[str, Optional[str]] = {}  # fallback edges
    start_node: Optional[str] = None

class GraphCreateResponse(BaseModel):
    graph_id: str

class GraphRunRequest(BaseModel):
    graph_id: str
    initial_state: Dict[str, Any]
    async_run: Optional[bool] = True

class GraphRunResponse(BaseModel):
    run_id: str
    state: Dict[str, Any]
    log: list

class NodeResult(BaseModel):
    next: Optional[str] = None
    meta: Dict[str, Any] = {}
