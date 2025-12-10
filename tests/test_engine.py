import pytest
import asyncio
from app.storage import InMemoryStorage
from app.engine import Engine
from app.nodes import NODE_REGISTRY

@pytest.mark.asyncio
async def test_simple_flow():
    storage = InMemoryStorage()
    # simple graph: a single node that finishes
    graph = {
        "nodes": {"suggest": "suggest_improvements"},
        "edges": {"suggest": None},
        "start_node": "suggest"
    }
    gid = storage.create_graph(graph)
    initial_state = {"code": "def a():\n    pass", "quality_threshold": 0}
    rid = storage.create_run(gid, initial_state)
    engine = Engine(storage)
    await engine.run_once(gid, rid)
    run = storage.get_run(rid)
    assert run["status"] in ("succeeded", "failed")
    assert "quality_score" in run["state"]

@pytest.mark.asyncio
async def test_looping_flow():
    storage = InMemoryStorage()
    graph = {
        "nodes": {
            "extract": "extract_functions",
            "check": "check_complexity",
            "detect": "detect_issues",
            "suggest": "suggest_improvements"
        },
        "edges": {
            "extract": "check",
            "check": "detect",
            "detect": "suggest",
            "suggest": None
        },
        "start_node": "extract"
    }
    gid = storage.create_graph(graph)
    initial_state = {"code": "def f():\n    pass\n\n# TODO: fix", "complexity_threshold": 0, "quality_threshold": 90}
    rid = storage.create_run(gid, initial_state)
    engine = Engine(storage)
    await engine.run_once(gid, rid)
    run = storage.get_run(rid)
    assert run["status"] in ("succeeded", "failed")
    assert isinstance(run["log"], list)
