from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from .core import *

app = FastAPI(title='MCP Gateway', version="0.1.0")

@app.get("/health")
def health():
    return {"status": "ok"}

from typing import Literal, Any
class Call(BaseModel):
    role: Literal["viewer","analyst"] = "viewer"
    tool: Literal["list_policy_keys","lookup_policy"]
    arguments: dict[str,Any] = Field(default_factory=dict)
@app.post("/tools/call")
def call(req: Call):
    try: return gateway.invoke(req.role,req.tool,req.arguments)
    except PermissionError as exc: raise HTTPException(403,str(exc))
    except ValueError as exc: raise HTTPException(400,str(exc))
