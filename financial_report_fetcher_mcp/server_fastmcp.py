"""
FastMCP Server for Financial Report Fetcher.
Alternative implementation using the FastMCP framework for simpler setup.
"""

from fastmcp import FastMCP
from dotenv import load_dotenv

from fetcher import fetch_financial_report as _fetch_financial_report


# Load environment variables
load_dotenv()

# Create FastMCP server instance
mcp = FastMCP("Financial Report Fetcher")


@mcp.tool()
async def fetch_financial_report(
    entity: str,
    report_type: str,
    period: str
) -> dict:
    """
    Fetches a financial report from a company's investor relations site.
    
    This tool:
    1. Uses an AI-powered browser to navigate to the company's investor relations site
    2. Finds the specified report (e.g., Pillar 3 Disclosure, Annual Report, 10-K)
    3. Extracts the content and converts it to clean Markdown
    
    Supports PDF and HTML reports. Handles complex navigation automatically.
    
    Args:
        entity: Company name (e.g., 'Citigroup', 'JPMorgan Chase', 'Goldman Sachs')
        report_type: Type of financial report (e.g., 'Pillar 3 Disclosure', 'Annual Report', '10-K')
        period: Report period (e.g., 'Q3 2024', 'FY 2023', '2024')
    
    Returns:
        JSON with status, pdf_url, markdown_content, and source
    """
    return await _fetch_financial_report(
        entity=entity,
        report_type=report_type,
        period=period
    )


# Alternative: Resource for listing supported report types
@mcp.resource("report-types://list")
def get_supported_report_types() -> str:
    """List commonly supported financial report types."""
    report_types = [
        "Pillar 3 Disclosure",
        "Annual Report",
        "10-K",
        "10-Q",
        "Quarterly Report",
        "Semi-Annual Report",
        "ESG Report",
        "Sustainability Report",
        "Risk Report",
        "Capital Adequacy Report",
        "Proxy Statement",
        "8-K Current Report"
    ]
    return "\n".join(f"- {rt}" for rt in report_types)


if __name__ == "__main__":
    mcp.run()
