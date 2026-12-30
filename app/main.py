from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field, ConfigDict
from .core import gateway
from .security import configure_security, require_analyst

app = FastAPI(title="MCP Gateway", version="0.2.0")

configure_security(app, body_limit=1000000)


@app.get("/health")
def health():
    return {"status": "ok"}


from typing import Literal, Any


class Call(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Literal["viewer", "analyst"] = "viewer"
    tool: Literal["list_policy_keys", "lookup_policy"]
    arguments: dict[str, Any] = Field(default_factory=dict)


@app.post("/tools/call")
def call(req: Call, request: Request):
    if req.role == "analyst":
        require_analyst(request)
    try:
        return gateway.invoke(req.role, req.tool, req.arguments)
    except PermissionError as exc:
        raise HTTPException(403, str(exc))
    except ValueError as exc:
        raise HTTPException(400, str(exc))
