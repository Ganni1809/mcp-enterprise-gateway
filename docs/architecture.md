# Architecture: MCP Enterprise Agent Gateway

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

- Implements actual MCP stdio transport using the Python MCP SDK. Start with `MCP_ROLE=analyst python -m app.mcp_server` (PowerShell: set `$env:MCP_ROLE="analyst"` first).
- The MCP server sets the role from trusted local launch configuration; default is viewer.
- HTTP role is a caller-provided **demo** value only; this endpoint is not authentication. Do not expose it beyond localhost.
- Allowlisted operations are read-only. Every attempt records timestamp, tool, role and decision, without logging argument values. Audit is bounded in memory, not durable.
- Extension: signed identity, per-user role mapping, durable audit storage, external integrations and rate limits.

## Trust and deployment boundary

The sample system is a local reference implementation, not a hardened multi-tenant service. Bind to localhost; before exposing it, add authentication, rate limits, persistent storage as appropriate, monitoring and review of privacy/security requirements. Never use real customer data in the included fixtures. Test with representative data before making performance claims.

## Verification

Run `python -m unittest discover -s tests -v`. Tests exercise deterministic behavior on synthetic inputs; no model-quality or production-throughput claim is implied.
