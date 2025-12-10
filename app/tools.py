from typing import Callable, Dict, Any

Tool = Callable[[dict], dict]
TOOLS: Dict[str, Tool] = {}

def register_tool(name: str):
    def deco(fn: Tool):
        TOOLS[name] = fn
        return fn
    return deco

@register_tool("complexity_check")
def complexity_check(state: dict) -> dict:
    code = state.get("code", "")
    complexity = code.count("def ") + code.count("class ")
    return {"complexity": complexity}

@register_tool("detect_smells")
def detect_smells(state: dict) -> dict:
    code = state.get("code", "")
    issues = code.lower().count("todo") + code.lower().count("fixme")
    return {"issues": issues}

@register_tool("suggest_improvements")
def suggest_improvements(state: dict) -> dict:
    suggestions = []
    if state.get("issues", 0) > 0:
        suggestions.append("Resolve TODOs/FIXMEs.")
    if state.get("complexity", 0) > 8:
        suggestions.append("Refactor large module.")
    if not suggestions:
        suggestions.append("No changes suggested.")
    return {"suggestions": suggestions}
