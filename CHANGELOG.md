# Changelog

## Version 1.0.1 (Current)

### Fixed
- **Removed deprecated `dependencies` parameter** from FastMCP initialization
  - This was causing a deprecation warning that Claude Desktop was trying to parse as JSON
  - The warning message "Unexpected token '/', "/Users/anr"... is not valid JSON" was due to this
  - Server now initializes cleanly without warnings

### Added
- Created `fastmcp.json` configuration file (recommended by FastMCP 2.11.4+)
- Added this CHANGELOG.md file

### Technical Details
The issue was that the deprecation warning was being output to stdout:
```
DeprecationWarning: The 'dependencies' parameter is deprecated...
```

Claude Desktop expects pure JSON-RPC messages on stdio, so any extra output causes parsing errors. By removing the deprecated parameter, the server now starts cleanly.

## Version 1.0.0 (Initial Release)

### Added
- Initial Wikidata SPARQL MCP server implementation
- Three main tools:
  - `sparql_query` - Execute SPARQL queries
  - `search_entities` - Search for Wikidata entities
  - `get_entity_info` - Get detailed entity information
- Two resources:
  - `wikidata://examples/queries` - Example queries
  - `wikidata://help/prefixes` - SPARQL prefix documentation
- Support for both stdio and HTTP (SSE) transports
- Comprehensive documentation and examples
- Installation and setup scripts
