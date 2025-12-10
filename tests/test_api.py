import pytest
from httpx import AsyncClient
from app.main import app
from app.storage import InMemoryStorage

@pytest.mark.asyncio
async def test_create_and_run_api():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        # create graph
        payload = {
            "nodes": {
                "suggest": "suggest_improvements"
            },
            "edges": {"suggest": None},
            "start_node": "suggest"
        }
        r = await ac.post("/graph/create", json=payload)
        assert r.status_code == 200
        gid = r.json()["graph_id"]
        # run graph sync
        run_payload = {
            "graph_id": gid,
            "initial_state": {"code": "def a(): pass", "quality_threshold": 0},
            "async_run": False
        }
        rr = await ac.post("/graph/run", json=run_payload)
        assert rr.status_code == 200
        data = rr.json()
        assert "run_id" in data
        # get state
        gr = await ac.get(f"/graph/state/{data['run_id']}")
        assert gr.status_code == 200
        assert "status" in gr.json()
