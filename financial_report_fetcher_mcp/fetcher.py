"""
Fetcher Module - Core logic combining Navigator and Extractor.
This module orchestrates the complete workflow for fetching financial reports.
"""

import asyncio
from typing import Optional
from dataclasses import dataclass, asdict
from enum import Enum

from navigator import ReportNavigator, NavigationResult
from extractor import ReportExtractor, ExtractionResult


class FetchStatus(str, Enum):
    """Status of the fetch operation."""
    SUCCESS = "success"
    NAVIGATION_FAILED = "navigation_failed"
    EXTRACTION_FAILED = "extraction_failed"
    ERROR = "error"


@dataclass
class FetchResult:
    """Complete result from the fetch operation."""
    status: str
    pdf_url: Optional[str] = None
    markdown_content: Optional[str] = None
    source: Optional[str] = None
    error: Optional[str] = None
    navigation_steps: int = 0
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        result = {
            "status": self.status,
        }
        if self.pdf_url:
            result["pdf_url"] = self.pdf_url
        if self.markdown_content:
            result["markdown_content"] = self.markdown_content
        if self.source:
            result["source"] = self.source
        if self.error:
            result["error"] = self.error
        if self.navigation_steps > 0:
            result["navigation_steps"] = self.navigation_steps
        return result


class FinancialReportFetcher:
    """
    Orchestrates the complete workflow for fetching financial reports.
    
    Workflow:
    1. Use Navigator to find the report URL via agentic browsing
    2. Use Extractor to clean and convert content to Markdown
    3. Return combined result
    """
    
    def __init__(self):
        self.navigator = ReportNavigator()
        self.extractor = ReportExtractor()
    
    async def fetch_report(
        self,
        entity: str,
        report_type: str,
        period: str
    ) -> FetchResult:
        """
        Fetch a financial report.
        
        Args:
            entity: Company name (e.g., "Citigroup")
            report_type: Type of report (e.g., "Pillar 3 Disclosure")
            period: Report period (e.g., "Q3 2024")
            
        Returns:
            FetchResult with URL, content, and status
        """
        try:
            # Step 1: Find the URL (Agentic Navigation)
            nav_result = await self.navigator.find_report_url(
                entity=entity,
                report_type=report_type,
                period=period
            )
            
            if not nav_result.success or not nav_result.url:
                return FetchResult(
                    status=FetchStatus.NAVIGATION_FAILED.value,
                    error=nav_result.error or "Failed to find report URL",
                    navigation_steps=nav_result.steps_taken
                )
            
            # Step 2: Extract content (Scraping & Cleaning)
            extract_result = await self.extractor.extract_content_async(nav_result.url)
            
            if not extract_result.success:
                return FetchResult(
                    status=FetchStatus.EXTRACTION_FAILED.value,
                    pdf_url=nav_result.url,
                    error=extract_result.error or "Failed to extract content",
                    source=f"{entity} Official Site",
                    navigation_steps=nav_result.steps_taken
                )
            
            # Step 3: Return combined result
            return FetchResult(
                status=FetchStatus.SUCCESS.value,
                pdf_url=nav_result.url,
                markdown_content=extract_result.markdown_content,
                source=f"{entity} Official Site",
                navigation_steps=nav_result.steps_taken
            )
            
        except Exception as e:
            return FetchResult(
                status=FetchStatus.ERROR.value,
                error=f"Unexpected error: {str(e)}"
            )


# Convenience function for direct usage
async def fetch_financial_report(
    entity: str,
    report_type: str,
    period: str
) -> dict:
    """
    Convenience function to fetch a financial report.
    
    Args:
        entity: Company name
        report_type: Type of report
        period: Report period
        
    Returns:
        Dictionary with fetch result
    """
    fetcher = FinancialReportFetcher()
    result = await fetcher.fetch_report(entity, report_type, period)
    return result.to_dict()


# CLI entry point for testing
if __name__ == "__main__":
    import sys
    from dotenv import load_dotenv
    
    load_dotenv()
    
    async def main():
        # Default test parameters
        entity = sys.argv[1] if len(sys.argv) > 1 else "Citigroup"
        report_type = sys.argv[2] if len(sys.argv) > 2 else "Pillar 3 Disclosure"
        period = sys.argv[3] if len(sys.argv) > 3 else "Q3 2024"
        
        print(f"Fetching: {entity} - {report_type} - {period}")
        print("-" * 50)
        
        result = await fetch_financial_report(entity, report_type, period)
        
        import json
        print(json.dumps(result, indent=2, ensure_ascii=False))
    
    asyncio.run(main())
