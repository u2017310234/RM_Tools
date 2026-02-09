"""
Extractor Module - Content extraction using Firecrawl.
This module handles the "Clean and Extract" step using Firecrawl's API.
"""

from typing import Optional
from dataclasses import dataclass

from firecrawl import FirecrawlApp

from config import get_settings


@dataclass
class ExtractionResult:
    """Result from content extraction."""
    success: bool
    markdown_content: Optional[str] = None
    title: Optional[str] = None
    source_url: Optional[str] = None
    error: Optional[str] = None
    metadata: Optional[dict] = None


class ReportExtractor:
    """
    Uses Firecrawl to extract and clean content from financial report URLs.
    Handles both PDF and HTML documents automatically.
    """
    
    def __init__(self):
        self.settings = get_settings()
        self._client = None
    
    @property
    def client(self) -> FirecrawlApp:
        """Lazy initialization of Firecrawl client."""
        if self._client is None:
            self._client = FirecrawlApp(api_key=self.settings.firecrawl_api_key)
        return self._client
    
    def extract_content(self, url: str) -> ExtractionResult:
        """
        Extract content from a URL using Firecrawl.
        
        Firecrawl automatically handles:
        - PDF parsing and OCR
        - HTML to Markdown conversion
        - Content cleaning and formatting
        
        Args:
            url: URL to extract content from
            
        Returns:
            ExtractionResult with markdown content or error
        """
        try:
            # Scrape the URL with markdown format
            result = self.client.scrape_url(
                url,
                params={
                    'formats': ['markdown'],
                    'onlyMainContent': True,  # Remove navigation, headers, footers
                }
            )
            
            if result and 'markdown' in result:
                return ExtractionResult(
                    success=True,
                    markdown_content=result.get('markdown', ''),
                    title=result.get('metadata', {}).get('title'),
                    source_url=url,
                    metadata=result.get('metadata', {})
                )
            
            # Handle alternative response structure
            if result and 'content' in result:
                return ExtractionResult(
                    success=True,
                    markdown_content=result.get('content', ''),
                    title=result.get('title'),
                    source_url=url,
                    metadata=result.get('metadata', {})
                )
            
            return ExtractionResult(
                success=False,
                source_url=url,
                error=f"Unexpected response format from Firecrawl: {list(result.keys()) if result else 'None'}"
            )
            
        except Exception as e:
            return ExtractionResult(
                success=False,
                source_url=url,
                error=f"Extraction failed: {str(e)}"
            )
    
    async def extract_content_async(self, url: str) -> ExtractionResult:
        """
        Async wrapper for content extraction.
        
        Note: Firecrawl client is synchronous, so we run it in executor.
        
        Args:
            url: URL to extract content from
            
        Returns:
            ExtractionResult
        """
        import asyncio
        
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.extract_content, url)


# Convenience function for direct usage
def extract_report_content(url: str) -> ExtractionResult:
    """
    Convenience function to extract content from a report URL.
    
    Args:
        url: Report URL
        
    Returns:
        ExtractionResult
    """
    extractor = ReportExtractor()
    return extractor.extract_content(url)


async def extract_report_content_async(url: str) -> ExtractionResult:
    """
    Async convenience function to extract content from a report URL.
    
    Args:
        url: Report URL
        
    Returns:
        ExtractionResult
    """
    extractor = ReportExtractor()
    return await extractor.extract_content_async(url)
