# MCP Enterprise Agent Gateway

A local Model Context Protocol tool server with scoped tool authorization, strict inputs, read-only tools and audit records. Includes an HTTP demo adapter.

> Portfolio reference implementation. Runs locally using synthetic data and deterministic components. It is not a claimed production deployment or benchmark.

## Architecture

```mermaid
flowchart TD
 C[MCP client] --> M[FastMCP stdio server]
 H[Local HTTP demo] --> P[Policy gateway]
 M --> P
 P --> A{Role allows tool?}
 A -->|No| D[Reject and audit]
 A -->|Yes| T[Typed read-only tool]
 T --> L[Audit record]
 T --> R[Result]
```

See [architecture notes](docs/architecture.md) for design choices, limitations and extension points.

## Quick start

Requires Python 3.11 or 3.12.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/docs for interactive API documentation. All sample inputs are synthetic.

### Example

POST `/tools/call` with this JSON using Swagger UI:

```json
{
  "role": "analyst",
  "tool": "lookup_policy",
  "arguments": {
    "key": "retention"
  }
}
```

### Docker

```bash
docker compose up --build
```

Open http://127.0.0.1:8000/docs. Stop with `docker compose down`.

## Engineering notes

- Implements actual MCP stdio transport using the Python MCP SDK. Start with `MCP_ROLE=analyst python -m app.mcp_server` (PowerShell: set `$env:MCP_ROLE="analyst"` first).
- The MCP server sets the role from trusted local launch configuration; default is viewer.
- HTTP role is a caller-provided **demo** value only; this endpoint is not authentication. Do not expose it beyond localhost.
- Allowlisted operations are read-only. Every attempt records timestamp, tool, role and decision, without logging argument values. Audit is bounded in memory, not durable.
- Extension: signed identity, per-user role mapping, durable audit storage, external integrations and rate limits.

## Repository layout

- `app/`: application and service logic
- `data/`: synthetic fixtures
- `tests/`: unit and API tests
- `docs/`: architecture and limitations
- `.github/workflows/ci.yml`: test workflow
- `Dockerfile`, `compose.yaml`: reproducible container entry point

No API keys are required for the default mode. Do not commit real secrets, private documents or production telemetry.
