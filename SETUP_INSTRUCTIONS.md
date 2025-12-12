# Claude Desktop Configuration Setup Instructions

## Step 1: Install Dependencies

First, make sure the required Python packages are installed:

```bash
cd /Users/anr/Documents/Claude/wikidata-mcp
pip3 install -r requirements.txt
```

Or use the quick start script:
```bash
chmod +x quickstart.sh
./quickstart.sh
```

## Step 2: Locate Your Claude Desktop Config File

The Claude Desktop configuration file is located at:

**macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`

**Windows:** `%APPDATA%\Claude\claude_desktop_config.json`

**Linux:** `~/.config/Claude/claude_desktop_config.json`

## Step 3: Update Configuration

### Option A: Replace Entire Config (if file doesn't exist or is empty)

Copy the entire contents of `claude_desktop_config.json` from this directory to the Claude Desktop config location.

```bash
# On macOS:
cp /Users/anr/Documents/Claude/wikidata-mcp/claude_desktop_config.json \
   ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

### Option B: Merge with Existing Config (if you have other MCP servers)

If you already have other MCP servers configured, you need to add the wikidata server to your existing config. Open your existing config file and add the "wikidata" entry under "mcpServers":

```json
{
  "mcpServers": {
    "wikidata": {
      "command": "python3",
      "args": [
        "/Users/anr/Documents/Claude/wikidata-mcp/server.py"
      ],
      "env": {}
    },
    "your-other-server": {
      ...existing servers...
    }
  }
}
```

## Step 4: Restart Claude Desktop

After updating the configuration:
1. Completely quit Claude Desktop (Cmd+Q on macOS)
2. Relaunch Claude Desktop

## Step 5: Verify Installation

Once Claude Desktop restarts, you can verify the MCP server is working by asking questions like:

- "Search Wikidata for Albert Einstein"
- "Find Nobel Prize winners in Physics"
- "What are the largest cities in Switzerland?"
- "Tell me about Joe Biden using Wikidata"

## Troubleshooting

### Server Not Showing Up

1. Check that the config file is in the correct location
2. Verify the JSON syntax is valid (use a JSON validator)
3. Make sure the path to server.py is correct
4. Check Claude Desktop logs (if available)

### Python Dependencies Missing

If you get import errors, install the dependencies:
```bash
pip3 install fastmcp httpx
```

### Permission Issues

Make sure the server.py file has execute permissions:
```bash
chmod +x /Users/anr/Documents/Claude/wikidata-mcp/server.py
```

### Alternative: Use UV (Recommended)

If you prefer using UV instead of pip, update your config to:

```json
{
  "mcpServers": {
    "wikidata": {
      "command": "uvx",
      "args": [
        "--from",
        "fastmcp",
        "--with",
        "httpx",
        "python3",
        "/Users/anr/Documents/Claude/wikidata-mcp/server.py"
      ]
    }
  }
}
```

## Testing Without Claude Desktop

You can test the server independently:

```bash
cd /Users/anr/Documents/Claude/wikidata-mcp

# Test with example script
python3 example_usage.py

# Run server in HTTP mode for testing
python3 server.py --http
# Then open http://localhost:8000 in your browser
```

## Available Tools After Setup

Once configured, you'll have access to:

1. **sparql_query** - Execute custom SPARQL queries
2. **search_entities** - Search for Wikidata entities
3. **get_entity_info** - Get detailed entity information

And resources:
- **wikidata://examples/queries** - Example queries
- **wikidata://help/prefixes** - SPARQL prefix documentation

## Need Help?

- Check the main README.md for detailed documentation
- See EXAMPLES.md for query examples
- Run example_usage.py to test locally
