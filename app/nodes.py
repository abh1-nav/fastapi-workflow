import asyncio
from typing import Dict, Any, Optional
from app.models import NodeResult
from app.tools import TOOLS

NODE_REGISTRY = {}

def register_node(key: str):
    def deco(fn):
        NODE_REGISTRY[key] = fn
        return fn
    return deco

@register_node("extract_functions")
async def extract_functions(state: Dict[str, Any]) -> NodeResult:
    code = state.get("code", "")
    funcs = [blk.strip() for blk in code.split("\n\n") if blk.strip()]
    state["functions"] = funcs
    state.setdefault("log", []).append(f"extracted {len(funcs)} functions")
    return NodeResult(next="check_complexity")

@register_node("check_complexity")
async def check_complexity(state: Dict[str, Any]) -> NodeResult:
    res = TOOLS["complexity_check"](state)
    state.update(res)
    state.setdefault("log", []).append(f"complexity={res.get('complexity')}")
    if res.get("complexity", 0) > state.get("complexity_threshold", 5):
        return NodeResult(next="detect_issues")
    return NodeResult(next="suggest_improvements")

@register_node("detect_issues")
async def detect_issues(state: Dict[str, Any]) -> NodeResult:
    res = TOOLS["detect_smells"](state)
    state.update(res)
    state.setdefault("log", []).append(f"issues={res.get('issues')}")
    return NodeResult(next="suggest_improvements")

@register_node("suggest_improvements")
async def suggest_improvements_node(state: Dict[str, Any]) -> NodeResult:
    res = TOOLS["suggest_improvements"](state)
    state.update(res)
    state.setdefault("log", []).append("suggestions_added")
    complexity = state.get("complexity", 0)
    issues = state.get("issues", 0)
    quality_score = max(0, 100 - (complexity * 5 + issues * 10))
    state["quality_score"] = quality_score
    state.setdefault("log", []).append(f"quality_score={quality_score}")
    if quality_score >= state.get("quality_threshold", 80):
        return NodeResult(next=None)
    # simulate a small fix and loop
    state["code"] = state.get("code", "") + "\n# small fix applied"
    state.setdefault("log", []).append("applied_small_fix; looping")
    return NodeResult(next="check_complexity")
