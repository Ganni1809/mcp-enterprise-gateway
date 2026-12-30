import unittest
from fastapi.testclient import TestClient
from app.main import app
from app.core import *

client = TestClient(app)


class GatewayTests(unittest.TestCase):
    def test_deny(self):
        self.assertEqual(
            client.post(
                "/tools/call",
                json={
                    "tool": "lookup_policy",
                    "role": "viewer",
                    "arguments": {"key": "retention"},
                },
            ).status_code,
            403,
        )

    def test_allow(self):
        from unittest.mock import patch

        with patch.dict("os.environ", {"PORTFOLIO_ANALYST_TOKEN": "a" * 32}):
            self.assertEqual(
                client.post(
                    "/tools/call",
                    json={
                        "tool": "lookup_policy",
                        "role": "analyst",
                        "arguments": {"key": "retention"},
                    },
                    headers={"X-Portfolio-Analyst-Token": "a" * 32},
                ).status_code,
                200,
            )

    def test_invalid_audited(self):
        g = Gateway()
        with self.assertRaises(ValueError):
            g.invoke("analyst", "lookup_policy", {"key": "unknown"})
        self.assertEqual(g.records()[0]["decision"], "denied")

    def test_mcp_import(self):
        from app.mcp_server import server

        self.assertIsNotNone(server)

    def test_stdio_protocol(self):
        import asyncio, sys, os
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        async def scenario():
            params = StdioServerParameters(
                command=sys.executable,
                args=["-m", "app.mcp_server"],
                env={**os.environ, "MCP_ROLE": "analyst"},
            )
            async with stdio_client(params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    tools = await session.list_tools()
                    self.assertIn("lookup_policy", [t.name for t in tools.tools])
                    result = await session.call_tool(
                        "lookup_policy", {"key": "retention"}
                    )
                    self.assertFalse(result.isError)

        asyncio.run(asyncio.wait_for(scenario(), 20))
