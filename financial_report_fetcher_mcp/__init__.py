"""
Financial Report Fetcher MCP
============================

A Model Context Protocol (MCP) server that provides a standardized tool
for fetching and parsing financial reports from company investor relations sites.

Components:
- navigator: Agentic URL finding using browser-use
- extractor: Content extraction using Firecrawl
- fetcher: Orchestration of the complete workflow
- server: MCP server implementation
"""

from .fetcher import (
    FinancialReportFetcher,
    fetch_financial_report,
    FetchResult,
    FetchStatus
)
from .navigator import (
    ReportNavigator,
    find_financial_report_url,
    NavigationResult
)
from .extractor import (
    ReportExtractor,
    extract_report_content,
    ExtractionResult
)

__version__ = "0.1.0"
__all__ = [
    "FinancialReportFetcher",
    "fetch_financial_report",
    "FetchResult",
    "FetchStatus",
    "ReportNavigator",
    "find_financial_report_url",
    "NavigationResult",
    "ReportExtractor",
    "extract_report_content",
    "ExtractionResult",
]
