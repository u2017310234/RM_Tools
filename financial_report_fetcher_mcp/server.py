"""
MCP Server for Financial Report Fetcher.
Exposes the fetch_financial_report tool via Model Context Protocol.
"""

import asyncio
import json
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from dotenv import load_dotenv

from fetcher import fetch_financial_report


# Load environment variables
load_dotenv()

# Create MCP server instance
server = Server("financial-report-fetcher")


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools."""
    return [
        Tool(
            name="fetch_financial_report",
            description="""Fetches a financial report from a company's investor relations site.

This tool:
1. Uses an AI-powered browser to navigate to the company's investor relations site
2. Finds the specified report (e.g., Pillar 3 Disclosure, Annual Report, 10-K)
3. Extracts the content and converts it to clean Markdown

Supports PDF and HTML reports. Handles complex navigation automatically.""",
            inputSchema={
                "type": "object",
                "properties": {
                    "entity": {
                        "type": "string",
                        "description": "Company name (e.g., 'Citigroup', 'JPMorgan Chase', 'Goldman Sachs')"
                    },
                    "report_type": {
                        "type": "string",
                        "description": "Type of financial report (e.g., 'Pillar 3 Disclosure', 'Annual Report', '10-K', 'Quarterly Report')"
                    },
                    "period": {
                        "type": "string",
                        "description": "Report period (e.g., 'Q3 2024', 'FY 2023', '2024')"
                    }
                },
                "required": ["entity", "report_type", "period"]
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    """Handle tool calls."""
    if name == "fetch_financial_report":
        # Validate arguments
        entity = arguments.get("entity")
        report_type = arguments.get("report_type")
        period = arguments.get("period")
        
        if not all([entity, report_type, period]):
            return [TextContent(
                type="text",
                text=json.dumps({
                    "status": "error",
                    "error": "Missing required arguments: entity, report_type, and period are all required"
                }, indent=2)
            )]
        
        # Fetch the report
        result = await fetch_financial_report(
            entity=entity,
            report_type=report_type,
            period=period
        )
        
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2, ensure_ascii=False)
        )]
    
    return [TextContent(
        type="text",
        text=json.dumps({
            "status": "error",
            "error": f"Unknown tool: {name}"
        }, indent=2)
    )]


async def main():
    """Run the MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
