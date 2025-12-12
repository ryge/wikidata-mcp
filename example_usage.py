#!/usr/bin/env python3
"""
Example usage script for the Wikidata MCP server.

This script demonstrates how to use the MCP client to interact with
the Wikidata SPARQL server programmatically.
"""

import asyncio
from fastmcp import Client
from server import mcp


async def example_entity_search():
    """Example: Search for entities"""
    print("\n=== Example 1: Entity Search ===")
    print("Searching for 'Albert Einstein'...")
    
    async with Client(mcp) as client:
        result = await client.call_tool(
            "search_entities",
            {"search_term": "Albert Einstein", "limit": 3}
        )
        print(f"Found {len(result)} results:")
        for entity in result:
            print(f"  - {entity['label']} ({entity['id']}): {entity['description']}")


async def example_entity_info():
    """Example: Get entity information"""
    print("\n=== Example 2: Entity Information ===")
    print("Getting info for Q937 (Albert Einstein)...")
    
    async with Client(mcp) as client:
        result = await client.call_tool(
            "get_entity_info",
            {"entity_id": "Q937"}
        )
        print(f"Label: {result['label']}")
        print(f"Description: {result['description']}")
        print(f"Aliases: {', '.join(result.get('aliases', []))}")
        print(f"Number of claims: {result['claims_count']}")
        print(f"URL: {result['url']}")


async def example_sparql_query():
    """Example: Execute a SPARQL query"""
    print("\n=== Example 3: SPARQL Query ===")
    print("Finding Nobel Prize winners in Physics (last 10)...")
    
    query = """
    SELECT ?person ?personLabel ?awardYear WHERE {
      ?person wdt:P166 wd:Q38104 .
      OPTIONAL { ?person p:P166 [ps:P166 wd:Q38104; pq:P585 ?awardYear] . }
      SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
    }
    ORDER BY DESC(?awardYear)
    LIMIT 10
    """
    
    async with Client(mcp) as client:
        result = await client.call_tool(
            "sparql_query",
            {"query": query}
        )
        
        if "error" not in result:
            bindings = result.get("results", {}).get("bindings", [])
            print(f"Found {len(bindings)} winners:")
            for binding in bindings:
                person = binding.get("personLabel", {}).get("value", "Unknown")
                year = binding.get("awardYear", {}).get("value", "Unknown year")
                if year != "Unknown year":
                    year = year[:4]  # Extract just the year
                print(f"  - {person} ({year})")
        else:
            print(f"Error: {result['error']}")


async def example_get_resource():
    """Example: Fetch a resource"""
    print("\n=== Example 4: Fetch Resource ===")
    print("Getting example queries resource...")
    
    async with Client(mcp) as client:
        result = await client.fetch_resource("wikidata://examples/queries")
        print("Resource retrieved successfully!")
        print(result[:500] + "..." if len(result) > 500 else result)


async def example_complex_query():
    """Example: More complex SPARQL query"""
    print("\n=== Example 5: Complex Query ===")
    print("Finding Swiss cities with population...")
    
    query = """
    SELECT ?city ?cityLabel ?population WHERE {
      ?city wdt:P31 wd:Q515 .           # instance of city
      ?city wdt:P17 wd:Q39 .            # country: Switzerland
      ?city wdt:P1082 ?population .     # population
      SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
    }
    ORDER BY DESC(?population)
    LIMIT 5
    """
    
    async with Client(mcp) as client:
        result = await client.call_tool(
            "sparql_query",
            {"query": query, "timeout": 30}
        )
        
        if "error" not in result:
            bindings = result.get("results", {}).get("bindings", [])
            print(f"Top {len(bindings)} Swiss cities by population:")
            for binding in bindings:
                city = binding.get("cityLabel", {}).get("value", "Unknown")
                pop = binding.get("population", {}).get("value", "Unknown")
                print(f"  - {city}: {pop:,}" if pop != "Unknown" else f"  - {city}: Unknown")
        else:
            print(f"Error: {result['error']}")


async def main():
    """Run all examples"""
    print("=" * 60)
    print("Wikidata MCP Server - Example Usage")
    print("=" * 60)
    
    try:
        await example_entity_search()
        await example_entity_info()
        await example_sparql_query()
        await example_get_resource()
        await example_complex_query()
        
        print("\n" + "=" * 60)
        print("All examples completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\nError running examples: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
