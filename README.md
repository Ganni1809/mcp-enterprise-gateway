# MCP Enterprise Agent Gateway

A local Model Context Protocol tool server with scoped tool authorization, strict inputs, read-only tools and audit records. Includes an HTTP demo adapter.

> Local reference implementation using synthetic data and deterministic components. Production deployment requires additional controls and validation.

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
  "role": "viewer",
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
- HTTP analyst calls require a valid analyst token; the role field alone cannot grant privileges. The viewer role is available for local demonstrations.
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


## Security and deployment

See [SECURITY.md](SECURITY.md) before running outside localhost. Request size, schema validation and response headers are enforced by the application. Set `PORTFOLIO_API_TOKEN` for authenticated API access (send `Authorization: Bearer <token>`), and `PORTFOLIO_ANALYST_TOKEN` for privileged actions (send via `X-Portfolio-Analyst-Token`). Use distinct random values of at least 32 characters. Do not expose the local demo to untrusted networks. Docker Compose uses reduced privileges and resource limits.
