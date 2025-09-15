"""MCP server setup and routes."""

import asyncio
from mcp.server import Server
from mcp.server.stdio import stdio_server

from .handlers import MCPHandlers


class MCPServer:
    """MCP server implementation."""

    def __init__(self):
        self.server = Server("colombian-institutional-data")
        self.handlers = MCPHandlers()

    def register_provider(self, provider):
        """Register a data provider with the server."""
        self.handlers.register_provider(provider)

    def setup_routes(self):
        """Setup MCP server routes."""

        @self.server.list_tools()
        async def list_tools():
            """List available tools."""
            return self.handlers.get_tools()

        @self.server.call_tool()
        async def call_tool(name: str, arguments: dict):
            """Handle tool calls."""
            if name == "query_data":
                return await self.handlers.handle_query_data(arguments)
            elif name == "get_provider_info":
                return await self.handlers.handle_get_provider_info(arguments)
            elif name == "get_schema":
                return await self.handlers.handle_get_schema(arguments)
            else:
                raise ValueError(f"Unknown tool: {name}")

    async def run(self):
        """Run the MCP server."""
        self.setup_routes()

        async with stdio_server() as streams:
            await self.server.run(
                streams[0], streams[1],
                self.server.create_initialization_options()
            )
