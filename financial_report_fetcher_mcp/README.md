# Financial Report Fetcher MCP

A Model Context Protocol (MCP) server that provides a standardized tool for fetching and parsing financial reports from company investor relations sites.

## Features

- **Agentic Navigation**: Uses `browser-use` to intelligently navigate complex investor relations websites
- **Automatic Content Extraction**: Uses `firecrawl-py` to extract and clean content from PDFs and HTML
- **MCP Standard**: Exposes functionality as a standardized MCP tool for easy integration

## Tech Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| Server Framework | `mcp` / `fastmcp` | MCP protocol implementation |
| Navigator | `browser-use` | LLM-controlled browser for finding URLs |
| Extractor | `firecrawl-py` | Content extraction and cleaning |
| LLM | `langchain-openai` | Powers the browser-use agent |

## Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or: venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers (required for browser-use)
playwright install chromium
```

## Configuration

Copy the example environment file and fill in your API keys:

```bash
cp .env.example .env
```

Required environment variables:

| Variable | Description |
|----------|-------------|
| `OPENAI_API_KEY` | OpenAI API key (required for browser-use agent) |
| `FIRECRAWL_API_KEY` | Firecrawl API key (required for content extraction) |

Optional variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_MODEL` | `gpt-4o` | OpenAI model to use |
| `BROWSER_USE_MAX_STEPS` | `15` | Max browser navigation steps |
| `BROWSER_USE_HEADLESS` | `true` | Run browser in headless mode |

## Usage

### As MCP Server

Using standard MCP SDK:
```bash
python server.py
```

Using FastMCP:
```bash
python server_fastmcp.py
```

### Direct Python Usage

```python
import asyncio
from fetcher import fetch_financial_report

async def main():
    result = await fetch_financial_report(
        entity="Citigroup",
        report_type="Pillar 3 Disclosure",
        period="Q3 2024"
    )
    print(result)

asyncio.run(main())
```

### Command Line Testing

```bash
python fetcher.py "Citigroup" "Pillar 3 Disclosure" "Q3 2024"
```

## Tool Specification

### `fetch_financial_report`

**Arguments:**

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `entity` | `string` | Yes | Company name (e.g., "Citigroup") |
| `report_type` | `string` | Yes | Type of report (e.g., "Pillar 3 Disclosure") |
| `period` | `string` | Yes | Report period (e.g., "Q3 2024") |

**Returns:**

```json
{
  "status": "success",
  "pdf_url": "https://...",
  "markdown_content": "# Pillar 3 Disclosures...",
  "source": "Citigroup Official Site"
}
```

**Error Response:**

```json
{
  "status": "navigation_failed",
  "error": "Could not find report URL",
  "navigation_steps": 15
}
```

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     MCP Server                               │
│  (server.py / server_fastmcp.py)                            │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                    Fetcher                                   │
│  (fetcher.py - Orchestration)                               │
└──────────┬──────────────────────────────────┬───────────────┘
           │                                  │
           ▼                                  ▼
┌──────────────────────────┐    ┌──────────────────────────────┐
│       Navigator          │    │         Extractor            │
│  (navigator.py)          │    │     (extractor.py)           │
│                          │    │                              │
│  ┌────────────────────┐  │    │  ┌────────────────────────┐  │
│  │   browser-use      │  │    │  │    firecrawl-py        │  │
│  │   + Playwright     │  │    │  │    (PDF/HTML → MD)     │  │
│  │   + LangChain      │  │    │  │                        │  │
│  └────────────────────┘  │    │  └────────────────────────┘  │
└──────────────────────────┘    └──────────────────────────────┘
```

## Workflow

1. **Step 1: Find the URL (Agentic Search)**
   - Initialize `browser-use` Agent with LangChain OpenAI
   - Navigate to company's investor relations site
   - Find and return the direct URL to the report

2. **Step 2: Clean and Extract (Scraper)**
   - Take the URL from Step 1
   - Call `firecrawl.scrape_url()` with markdown format
   - Firecrawl handles PDF OCR/parsing automatically

3. **Step 3: Return**
   - Combine URL and Markdown content
   - Return as structured JSON response

## Supported Report Types

- Pillar 3 Disclosure
- Annual Report
- 10-K / 10-Q
- Quarterly/Semi-Annual Reports
- ESG/Sustainability Reports
- Risk Reports
- Capital Adequacy Reports
- Proxy Statements

## Error Handling

| Error Type | Description |
|------------|-------------|
| `navigation_failed` | browser-use couldn't find the report URL |
| `extraction_failed` | Firecrawl couldn't extract content |
| `error` | Unexpected error occurred |

## MCP Client Configuration

Add to your MCP client configuration:

```json
{
  "mcpServers": {
    "financial-report-fetcher": {
      "command": "python",
      "args": ["/path/to/server.py"],
      "env": {
        "OPENAI_API_KEY": "your-key",
        "FIRECRAWL_API_KEY": "your-key"
      }
    }
  }
}
```

## License

MIT License
