#!/usr/bin/env python3
"""
Wikidata SPARQL MCP Server

This MCP server provides access to Wikidata's SPARQL endpoint, allowing
AI assistants to query the Wikidata knowledge base for facts and information.

The server exposes tools for executing SPARQL queries and searching entities.
"""

import asyncio
import logging
import os
import time
from typing import Optional, Dict, Any, List
import httpx
from fastmcp import FastMCP

# Configure logging to file only (keep stdout clean for MCP protocol)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/tmp/wikidata_mcp.log')
    ]
)
logger = logging.getLogger(__name__)

# Wikidata SPARQL endpoint
WIKIDATA_ENDPOINT = "https://query.wikidata.org/sparql"
WIKIDATA_ENTITY_SEARCH = "https://www.wikidata.org/w/api.php"
USER_AGENT = "MCP-Bot/1.0 (https://github.com/ryge/wikidata-mcp; wikidata-bot@ryge.org) wikidata-MCP/0.1"

# Rate limit: max requests per second (configurable via env var).
# Default is 0.2 req/s (1 request per 5 seconds) to avoid triggering
# Wikimedia's CDN rate-limiter on the SPARQL endpoint.
RATE_LIMIT_RPS = float(os.environ.get("WIKIDATA_MCP_RPS", "0.2"))


class RateLimiter:
    """Token-bucket rate limiter that enforces a max requests-per-second limit."""

    def __init__(self, rps: float):
        self._min_interval = 1.0 / rps
        self._lock = asyncio.Lock()
        self._last_request: float = 0.0

    async def acquire(self):
        async with self._lock:
            now = time.monotonic()
            wait = self._min_interval - (now - self._last_request)
            if wait > 0:
                logger.debug(f"Rate limiter: waiting {wait:.3f}s")
                await asyncio.sleep(wait)
            self._last_request = time.monotonic()


_rate_limiter = RateLimiter(RATE_LIMIT_RPS)
logger.info(f"Rate limit set to {RATE_LIMIT_RPS} req/s")

# Retry settings
MAX_RETRIES = int(os.environ.get("WIKIDATA_MCP_MAX_RETRIES", "3"))
INITIAL_BACKOFF = 2.0  # seconds


async def request_with_retry(
    client: httpx.AsyncClient,
    method: str,
    url: str,
    **kwargs,
) -> httpx.Response:
    """
    Make an HTTP request with retry + exponential backoff on 429.

    Wikimedia's SPARQL endpoint returns 429 when transiently rate-limited and
    403 when the IP has been blocked at the CDN layer.  These require different
    handling:
      - 429: respect Retry-After (or back off) and retry — the server is
             asking us to slow down temporarily.
      - 403: raise immediately — retrying only deepens the CDN block.
    """
    last_exc = None
    for attempt in range(MAX_RETRIES + 1):
        await _rate_limiter.acquire()
        try:
            response = await getattr(client, method)(url, **kwargs)

            if response.status_code == 403:
                # CDN-level IP block — do NOT retry, it makes the block worse.
                logger.error(
                    f"HTTP 403 from {url} — IP blocked at CDN layer. "
                    "Stop retrying; the block will expire on its own."
                )
                response.raise_for_status()

            if response.status_code != 429:
                response.raise_for_status()
                return response

            # 429 — transient rate limit; back off and retry
            retry_after = response.headers.get("Retry-After")
            if retry_after:
                wait = float(retry_after)
            else:
                wait = INITIAL_BACKOFF * (2 ** attempt)

            if attempt == MAX_RETRIES:
                logger.warning(
                    f"HTTP 429 from {url} — giving up after "
                    f"{MAX_RETRIES + 1} attempts"
                )
                response.raise_for_status()  # give up — raise the error

            logger.warning(
                f"HTTP 429 from {url} "
                f"(attempt {attempt + 1}/{MAX_RETRIES + 1}), "
                f"retrying in {wait:.1f}s"
            )
            await asyncio.sleep(wait)

        except httpx.HTTPStatusError:
            raise
        except Exception as e:
            last_exc = e
            if attempt == MAX_RETRIES:
                raise
            wait = INITIAL_BACKOFF * (2 ** attempt)
            logger.warning(
                f"Request error ({e}) on attempt {attempt + 1}/{MAX_RETRIES + 1}, "
                f"retrying in {wait:.1f}s"
            )
            await asyncio.sleep(wait)

    raise last_exc  # should not reach here


# Create the MCP server
mcp = FastMCP("Wikidata SPARQL Server")


@mcp.tool()
async def sparql_query(
    query: str,
    timeout: int = 30,
    format: str = "json"
) -> Dict[str, Any]:
    """
    Execute a SPARQL query against the Wikidata knowledge base.
    
    Args:
        query: The SPARQL query to execute. Should be a valid SPARQL 1.1 query.
        timeout: Query timeout in seconds (default: 30, max: 60)
        format: Response format - 'json' or 'xml' (default: 'json')
    
    Returns:
        Dictionary containing the query results with bindings for each result row.
    
    Example queries:
        - Get all humans born in Basel:
          SELECT ?person ?personLabel WHERE {
            ?person wdt:P31 wd:Q5 .
            ?person wdt:P19 wd:Q78 .
            SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
          }
        
        - Get properties of a specific entity (e.g., Albert Einstein - Q937):
          SELECT ?property ?propertyLabel ?value ?valueLabel WHERE {
            wd:Q937 ?p ?value .
            ?property wikibase:directClaim ?p .
            SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
          } LIMIT 50
    """
    # Limit timeout to Wikidata's maximum of 60 seconds
    timeout = min(timeout, 60)
    
    # Prepare headers
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/sparql-results+json" if format == "json" else "application/sparql-results+xml"
    }
    
    # Prepare query parameters
    params = {
        "query": query,
        "format": "json" if format == "json" else "xml"
    }
    
    try:
        async with httpx.AsyncClient(timeout=timeout, http2=True) as client:
            response = await request_with_retry(
                client, "get", WIKIDATA_ENDPOINT,
                params=params, headers=headers,
            )

            if format == "json":
                result = response.json()
                result["_metadata"] = {
                    "query": query,
                    "endpoint": WIKIDATA_ENDPOINT,
                    "result_count": len(result.get("results", {}).get("bindings", []))
                }
                return result
            else:
                return {"xml": response.text}

    except httpx.TimeoutException:
        return {
            "error": "Query timeout",
            "message": f"Query exceeded {timeout} seconds. Try simplifying your query or adding LIMIT clause.",
            "query": query
        }
    except httpx.HTTPStatusError as e:
        return {
            "error": "HTTP error",
            "status_code": e.response.status_code,
            "message": str(e),
            "query": query
        }
    except Exception as e:
        logger.error(f"Error executing SPARQL query: {e}")
        return {
            "error": "Query execution failed",
            "message": str(e),
            "query": query
        }


@mcp.tool()
async def search_entities(
    search_term: str,
    language: str = "en",
    limit: int = 10,
    type: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Search for Wikidata entities (items, properties) by name.
    
    Args:
        search_term: The term to search for
        language: Language code for search and labels (default: 'en')
        limit: Maximum number of results to return (default: 10, max: 50)
        type: Filter by entity type - 'item' or 'property' (optional)
    
    Returns:
        List of matching entities with their IDs, labels, and descriptions.
    
    Example:
        Search for "Albert Einstein" to find entity Q937
    """
    limit = min(limit, 50)
    
    params = {
        "action": "wbsearchentities",
        "search": search_term,
        "language": language,
        "limit": limit,
        "format": "json"
    }
    
    if type:
        params["type"] = type
    
    headers = {
        "User-Agent": USER_AGENT
    }
    
    try:
        async with httpx.AsyncClient(timeout=30, http2=True) as client:
            response = await request_with_retry(
                client, "get", WIKIDATA_ENTITY_SEARCH,
                params=params, headers=headers,
            )
            data = response.json()

            results = []
            for entity in data.get("search", []):
                results.append({
                    "id": entity.get("id"),
                    "label": entity.get("label"),
                    "description": entity.get("description", ""),
                    "url": entity.get("concepturi", ""),
                    "match": entity.get("match", {})
                })

            return results

    except Exception as e:
        logger.error(f"Error searching entities: {e}")
        return [{
            "error": "Search failed",
            "message": str(e),
            "search_term": search_term
        }]


@mcp.tool()
async def get_entity_info(
    entity_id: str,
    language: str = "en"
) -> Dict[str, Any]:
    """
    Get detailed information about a specific Wikidata entity.
    
    Args:
        entity_id: The Wikidata entity ID (e.g., 'Q937' for Albert Einstein)
        language: Language code for labels and descriptions (default: 'en')
    
    Returns:
        Detailed information about the entity including all properties and values.
    
    Example:
        Get information about Q937 (Albert Einstein)
    """
    params = {
        "action": "wbgetentities",
        "ids": entity_id,
        "languages": language,
        "format": "json"
    }
    
    headers = {
        "User-Agent": USER_AGENT
    }
    
    try:
        async with httpx.AsyncClient(timeout=30, http2=True) as client:
            response = await request_with_retry(
                client, "get", WIKIDATA_ENTITY_SEARCH,
                params=params, headers=headers,
            )
            data = response.json()

            if "entities" in data and entity_id in data["entities"]:
                entity = data["entities"][entity_id]
                
                # Extract key information
                result = {
                    "id": entity_id,
                    "label": entity.get("labels", {}).get(language, {}).get("value", ""),
                    "description": entity.get("descriptions", {}).get(language, {}).get("value", ""),
                    "aliases": [alias.get("value") for alias in entity.get("aliases", {}).get(language, [])],
                    "claims_count": len(entity.get("claims", {})),
                    "sitelinks_count": len(entity.get("sitelinks", {})),
                    "url": f"https://www.wikidata.org/wiki/{entity_id}"
                }
                
                # Add sample of claims (limited to avoid overwhelming output)
                if "claims" in entity:
                    result["sample_properties"] = list(entity["claims"].keys())[:20]
                
                return result
            else:
                return {
                    "error": "Entity not found",
                    "entity_id": entity_id
                }
                
    except httpx.HTTPStatusError as e:
        error_msg = f"HTTP {e.response.status_code}: {e.response.text[:200]}"
        logger.error(f"Error fetching entity info: {error_msg}")
        return {
            "error": "Failed to fetch entity",
            "message": error_msg,
            "entity_id": entity_id
        }
    except Exception as e:
        error_msg = f"{type(e).__name__}: {str(e)}"
        logger.error(f"Error fetching entity info: {error_msg}")
        return {
            "error": "Failed to fetch entity",
            "message": error_msg,
            "entity_id": entity_id
        }


@mcp.resource("wikidata://examples/queries")
def get_example_queries() -> str:
    """
    Get a collection of example SPARQL queries for common use cases.
    
    Returns:
        Markdown-formatted examples of useful Wikidata SPARQL queries.
    """
    return """# Example Wikidata SPARQL Queries

## 1. Find people born in a specific city
```sparql
SELECT ?person ?personLabel ?birthDate WHERE {
  ?person wdt:P31 wd:Q5 .          # instance of human
  ?person wdt:P19 wd:Q78 .         # place of birth: Basel
  OPTIONAL { ?person wdt:P569 ?birthDate . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
LIMIT 100
```

## 2. Get all properties of an entity (e.g., Albert Einstein - Q937)
```sparql
SELECT ?property ?propertyLabel ?value ?valueLabel WHERE {
  wd:Q937 ?p ?value .
  ?property wikibase:directClaim ?p .
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
LIMIT 50
```

## 3. Find Nobel Prize winners in Physics
```sparql
SELECT ?person ?personLabel ?awardYear WHERE {
  ?person wdt:P166 wd:Q38104 .     # award received: Nobel Prize in Physics
  OPTIONAL { ?person p:P166 [ps:P166 wd:Q38104; pq:P585 ?awardYear] . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
ORDER BY DESC(?awardYear)
LIMIT 50
```

## 4. Count entities by type
```sparql
SELECT ?type ?typeLabel (COUNT(?item) AS ?count) WHERE {
  ?item wdt:P31 ?type .
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
GROUP BY ?type ?typeLabel
ORDER BY DESC(?count)
LIMIT 20
```

## 5. Find countries and their capitals
```sparql
SELECT ?country ?countryLabel ?capital ?capitalLabel WHERE {
  ?country wdt:P31 wd:Q3624078 .   # sovereign state
  ?country wdt:P36 ?capital .      # capital
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
ORDER BY ?countryLabel
```

## Common Prefixes
- `wd:` - Wikidata entities (e.g., wd:Q5 for "human")
- `wdt:` - Direct properties (e.g., wdt:P31 for "instance of")
- `p:` - Property statements
- `ps:` - Simple property values
- `pq:` - Property qualifiers

## Important Property IDs
- P31: instance of
- P279: subclass of
- P19: place of birth
- P20: place of death
- P569: date of birth
- P570: date of death
- P166: award received
- P106: occupation
- P27: country of citizenship
"""


@mcp.resource("wikidata://help/prefixes")
def get_common_prefixes() -> str:
    """
    Get documentation about common Wikidata SPARQL prefixes and their usage.
    """
    return """# Wikidata SPARQL Prefixes

## Standard Prefixes (automatically included)

### Entity Prefixes
- `wd:` - Wikidata entities
  - Example: `wd:Q5` (human), `wd:Q937` (Albert Einstein)

- `wdt:` - Direct claims (truthy statements)
  - Example: `wdt:P31` (instance of), `wdt:P569` (date of birth)

### Statement Prefixes
- `p:` - Property statements (full statement with qualifiers and references)
- `ps:` - Simple values in statements
- `pq:` - Qualifiers
- `pr:` - References
- `pv:` - Values (for complex values)

### Schema Prefixes
- `wikibase:` - Wikibase ontology
- `bd:` - Blazegraph extensions
- `schema:` - Schema.org vocabulary
- `rdf:`, `rdfs:` - RDF and RDF Schema

## Example Usage

### Basic Pattern (direct claim)
```sparql
?person wdt:P31 wd:Q5 .  # person is instance of human
```

### Full Statement (with qualifiers)
```sparql
?person p:P166 ?award_statement .
?award_statement ps:P166 wd:Q38104 .  # Nobel Prize in Physics
?award_statement pq:P585 ?date .       # point in time qualifier
```

### With Labels
```sparql
SERVICE wikibase:label { 
  bd:serviceParam wikibase:language "en" . 
}
```
"""


def main():
    """Run the MCP server with support for both stdio and HTTP transports."""
    import sys
    
    # Check command line arguments for transport preference
    if len(sys.argv) > 1 and sys.argv[1] == "--http":
        logger.info("Starting Wikidata MCP server with HTTP transport on port 8000")
        mcp.run(transport="http")
    elif len(sys.argv) > 1 and sys.argv[1] == "--sse":
        logger.info("Starting Wikidata MCP server with HTTP transport on port 8000")
        mcp.run(transport="sse")
    else:
        logger.info("Starting Wikidata MCP server with stdio transport")
        mcp.run()


if __name__ == "__main__":
    main()
