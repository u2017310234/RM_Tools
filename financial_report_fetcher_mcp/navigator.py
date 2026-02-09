"""
Navigator Module - Agentic URL Finding using browser-use.
This module handles the "Find the URL" step using an LLM-controlled browser.
"""

import asyncio
from typing import Optional
from dataclasses import dataclass

from browser_use import Agent
from langchain_openai import ChatOpenAI

from config import get_settings


@dataclass
class NavigationResult:
    """Result from the agentic navigation."""
    success: bool
    url: Optional[str] = None
    error: Optional[str] = None
    steps_taken: int = 0


class ReportNavigator:
    """
    Uses browser-use to navigate to investor relations sites
    and find financial report URLs.
    """
    
    def __init__(self):
        self.settings = get_settings()
        self._llm = None
    
    @property
    def llm(self) -> ChatOpenAI:
        """Lazy initialization of LLM."""
        if self._llm is None:
            self._llm = ChatOpenAI(
                model=self.settings.openai_model,
                api_key=self.settings.openai_api_key,
                temperature=0.0  # Deterministic for navigation tasks
            )
        return self._llm
    
    def _build_task_prompt(
        self,
        entity: str,
        report_type: str,
        period: str
    ) -> str:
        """
        Build the task prompt for browser-use agent.
        
        Args:
            entity: Company name (e.g., "Citigroup")
            report_type: Type of report (e.g., "Pillar 3 Disclosure")
            period: Report period (e.g., "Q3 2024")
            
        Returns:
            Task prompt string for the agent
        """
        return f"""
You are a financial research assistant. Your task is to find a specific financial report.

OBJECTIVE:
Find the {report_type} for {entity} for the period {period}.

INSTRUCTIONS:
1. First, search for "{entity} investor relations" or go directly to {entity}'s official website.
2. Navigate to the Investor Relations section.
3. Look for regulatory filings, disclosures, or financial reports sections.
4. Find the {report_type} document for {period}.
5. Get the direct URL to the PDF or HTML report.

IMPORTANT:
- Do NOT download the file, only get the direct link URL.
- If you find multiple versions, prefer the PDF version.
- Return ONLY the direct URL to the document, nothing else.
- If you cannot find the exact report, explain why briefly.

The URL should end with .pdf, .html, or be a direct download link.
Return the URL as your final answer.
"""
    
    async def find_report_url(
        self,
        entity: str,
        report_type: str,
        period: str
    ) -> NavigationResult:
        """
        Use browser-use agent to find the financial report URL.
        
        Args:
            entity: Company name
            report_type: Type of financial report
            period: Report period
            
        Returns:
            NavigationResult with URL or error information
        """
        task = self._build_task_prompt(entity, report_type, period)
        
        try:
            # Initialize browser-use agent
            agent = Agent(
                task=task,
                llm=self.llm,
                max_steps=self.settings.browser_use_max_steps,
            )
            
            # Run the agent
            result = await agent.run()
            
            # Extract URL from result
            # browser-use returns the final message/result
            if result and isinstance(result, str):
                # Try to extract URL from the result
                url = self._extract_url(result)
                if url:
                    return NavigationResult(
                        success=True,
                        url=url,
                        steps_taken=agent.n_steps if hasattr(agent, 'n_steps') else 0
                    )
            
            # If we have a result object, try to get URL from it
            if hasattr(result, 'final_result'):
                url = self._extract_url(str(result.final_result))
                if url:
                    return NavigationResult(
                        success=True,
                        url=url,
                        steps_taken=getattr(result, 'n_steps', 0)
                    )
            
            return NavigationResult(
                success=False,
                error=f"Could not find report URL. Agent result: {str(result)[:500]}",
                steps_taken=getattr(agent, 'n_steps', 0)
            )
            
        except Exception as e:
            return NavigationResult(
                success=False,
                error=f"Navigation failed: {str(e)}"
            )
    
    def _extract_url(self, text: str) -> Optional[str]:
        """
        Extract URL from agent response text.
        
        Args:
            text: Response text that may contain a URL
            
        Returns:
            Extracted URL or None
        """
        import re
        
        # Pattern to match URLs
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
        
        matches = re.findall(url_pattern, text)
        
        # Prefer URLs that look like document links
        for url in matches:
            # Clean up trailing punctuation
            url = url.rstrip('.,;:)]}"\'')
            
            # Prefer PDF links
            if '.pdf' in url.lower():
                return url
        
        # Return first valid URL if no PDF found
        if matches:
            return matches[0].rstrip('.,;:)]}"\'')
        
        return None


# Convenience function for direct usage
async def find_financial_report_url(
    entity: str,
    report_type: str,
    period: str
) -> NavigationResult:
    """
    Convenience function to find a financial report URL.
    
    Args:
        entity: Company name
        report_type: Type of report
        period: Report period
        
    Returns:
        NavigationResult
    """
    navigator = ReportNavigator()
    return await navigator.find_report_url(entity, report_type, period)
