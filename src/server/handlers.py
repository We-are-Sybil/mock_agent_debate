"""Request handlers for the MCP server."""

import asyncio
from typing import Any, Dict, List, Optional
from mcp.server import Server
from mcp.types import Tool, TextContent

from ..core.base_provider import BaseDataProvider
from ..core.data_models import QueryRequest, QueryResponse, ErrorResponse
from ..core.exceptions import BasicAgentError


class MCPHandlers:
    """Handles MCP server requests."""

    def __init__(self):
        self.providers: Dict[str, BaseDataProvider] = {}

    def register_provider(self, provider: BaseDataProvider) -> None:
        """Register a data provider."""
        self.providers[provider.name] = provider

    def get_tools(self) -> List[Tool]:
        """Get list of available MCP tools."""
        tools = []

        # Add query tool
        tools.append(Tool(
            name="query_data",
            description="Query Colombian institutional data sources",
            inputSchema={
                "type": "object",
                "properties": {
                    "provider": {
                        "type": "string",
                        "description": "Name of the data provider",
                        "enum": list(self.providers.keys())
                    },
                    "parameters": {
                        "type": "object",
                        "description": "Query parameters specific to the provider",
                        "properties": {},
                        "additionalProperties": True
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of records to return",
                        "minimum": 1,
                        "maximum": 1000,
                        "default": 100
                    },
                    "offset": {
                        "type": "integer",
                        "description": "Number of records to skip",
                        "minimum": 0,
                        "default": 0
                    }
                },
                "required": ["provider"]
            }
        ))

        # Add provider info tool
        tools.append(Tool(
            name="get_provider_info",
            description="Get information about available data providers",
            inputSchema={
                "type": "object",
                "properties": {
                    "provider": {
                        "type": "string",
                        "description": "Name of the data provider (optional, returns all if not specified)",
                        "enum": list(self.providers.keys())
                    }
                },
                "required": []
            }
        ))

        # Add schema tool
        tools.append(Tool(
            name="get_schema",
            description="Get data schema for a specific provider",
            inputSchema={
                "type": "object",
                "properties": {
                    "provider": {
                        "type": "string",
                        "description": "Name of the data provider",
                        "enum": list(self.providers.keys())
                    }
                },
                "required": ["provider"]
            }
        ))

        return tools

    async def handle_query_data(self, arguments: Dict[str, Any]) -> List[TextContent]:
        """Handle data query requests."""
        try:
            provider_name = arguments.get("provider")
            if not provider_name or provider_name not in self.providers:
                return [TextContent(
                    type="text",
                    text=f"Error: Provider '{provider_name}' not found. Available providers: {list(self.providers.keys())}"
                )]

            provider = self.providers[provider_name]

            # Create query request
            query = QueryRequest(
                provider=provider_name,
                parameters=arguments.get("parameters", {}),
                limit=arguments.get("limit", 100),
                offset=arguments.get("offset", 0)
            )

            # Execute query
            response = await provider.execute_query(query)

            # Format response
            if response.success:
                result_text = f"Query successful for provider '{provider_name}':\n"
                result_text += f"Found {response.total_count} total records, returning {response.returned_count}\n"
                result_text += f"Query time: {response.query_time_ms:.2f}ms\n\n"

                if response.data:
                    result_text += "Sample records:\n"
                    for i, record in enumerate(response.data[:3]):  # Show first 3 records
                        result_text += f"\nRecord {i+1}:\n"
                        result_text += f"  ID: {record.id}\n"
                        result_text += f"  Timestamp: {record.timestamp}\n"
                        result_text += f"  Data: {record.data}\n"

                    if len(response.data) > 3:
                        result_text += f"\n... and {len(response.data) - 3} more records"
                else:
                    result_text += "No records found matching the query criteria."

                return [TextContent(type="text", text=result_text)]
            else:
                return [TextContent(
                    type="text",
                    text=f"Query failed for provider '{provider_name}'"
                )]

        except BasicAgentError as e:
            return [TextContent(type="text", text=f"Error: {str(e)}")]
        except Exception as e:
            return [TextContent(type="text", text=f"Unexpected error: {str(e)}")]

    async def handle_get_provider_info(self, arguments: Dict[str, Any]) -> List[TextContent]:
        """Handle provider info requests."""
        try:
            provider_name = arguments.get("provider")

            if provider_name:
                if provider_name not in self.providers:
                    return [TextContent(
                        type="text",
                        text=f"Error: Provider '{provider_name}' not found. Available providers: {list(self.providers.keys())}"
                    )]

                provider = self.providers[provider_name]
                info = provider.get_info()

                result_text = f"Provider: {info.name}\n"
                result_text += f"Category: {info.category}\n"
                result_text += f"Description: {info.description}\n"
                result_text += f"Version: {info.version}\n"
                result_text += f"Available endpoints: {', '.join(info.available_endpoints)}\n"

                return [TextContent(type="text", text=result_text)]
            else:
                # Return info for all providers
                result_text = f"Available data providers ({len(self.providers)}):\n\n"

                for name, provider in self.providers.items():
                    info = provider.get_info()
                    result_text += f"• {info.name} ({info.category})\n"
                    result_text += f"  Description: {info.description}\n"
                    result_text += f"  Endpoints: {', '.join(info.available_endpoints)}\n\n"

                return [TextContent(type="text", text=result_text)]

        except Exception as e:
            return [TextContent(type="text", text=f"Error: {str(e)}")]

    async def handle_get_schema(self, arguments: Dict[str, Any]) -> List[TextContent]:
        """Handle schema requests."""
        try:
            provider_name = arguments.get("provider")
            if not provider_name or provider_name not in self.providers:
                return [TextContent(
                    type="text",
                    text=f"Error: Provider '{provider_name}' not found. Available providers: {list(self.providers.keys())}"
                )]

            provider = self.providers[provider_name]
            schema = provider.get_schema()

            result_text = f"Schema for provider '{provider_name}':\n\n"
            result_text += str(schema)

            return [TextContent(type="text", text=result_text)]

        except Exception as e:
            return [TextContent(type="text", text=f"Error: {str(e)}")]
