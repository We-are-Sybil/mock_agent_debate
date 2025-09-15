"""Colombian Institutional Data MCP Server - Main Entry Point."""

import asyncio
import sys
from src.server.routes import MCPServer
from src.providers.economic.dane import DANEProvider
from src.providers.electoral.registraduria import RegistraduriaProvider


async def main():
    """Main entry point for the MCP server."""
    # Create server instance
    server = MCPServer()

    # Register data providers
    server.register_provider(DANEProvider())
    server.register_provider(RegistraduriaProvider())

    # Run the server
    try:
        await server.run()
    except KeyboardInterrupt:
        print("Server stopped by user")
    except Exception as e:
        print(f"Server error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
