# Quick Start Guide

## 🚀 Fastest Way to Get Started

### Option 1: Automated Installation (Recommended)

```bash
cd /Users/anr/Documents/Claude/wikidata-mcp
chmod +x install.sh
./install.sh
```

This script will:
- ✅ Install Python dependencies
- ✅ Create the config directory if needed
- ✅ Configure Claude Desktop (with backup of existing config)
- ✅ Verify the installation

Then:
1. **Quit Claude Desktop** completely (⌘Q on macOS)
2. **Restart Claude Desktop**
3. Ask Claude: *"Search Wikidata for Albert Einstein"*

### Option 2: Manual Installation

1. **Install dependencies:**
   ```bash
   cd /Users/anr/Documents/Claude/wikidata-mcp
   pip3 install -r requirements.txt
   ```

2. **Copy the config file:**
   ```bash
   cp claude_desktop_config.json ~/Library/Application\ Support/Claude/claude_desktop_config.json
   ```
   
   Or if you have existing MCP servers, manually merge the wikidata section into your existing config.

3. **Restart Claude Desktop**

## 📁 What Was Created

```
/Users/anr/Documents/Claude/wikidata-mcp/
├── server.py                              # Main MCP server
├── requirements.txt                        # Python dependencies
├── pyproject.toml                         # Python project config
├── README.md                              # Full documentation
├── EXAMPLES.md                            # 50+ SPARQL query examples
├── SETUP_INSTRUCTIONS.md                  # Detailed setup guide
├── QUICKSTART.md                          # This file
├── example_usage.py                       # Test script
├── quickstart.sh                          # Quick test script
├── install.sh                             # Automated installer
├── claude_desktop_config.json             # Config for Claude Desktop
├── claude_desktop_config_example.json     # Example config
└── .gitignore                             # Git ignore file
```

## 🧪 Test Without Claude Desktop

```bash
cd /Users/anr/Documents/Claude/wikidata-mcp
python3 example_usage.py
```

This will test all the server functions directly.

## 🔍 Example Queries to Try

Once configured with Claude Desktop, try asking:

- "Search Wikidata for Albert Einstein and tell me about him"
- "Find Nobel Prize winners in Physics from the last 10 years"
- "What are the largest cities in Switzerland by population?"
- "Tell me about the Eiffel Tower using Wikidata"
- "Find famous people born in Basel"
- "Show me paintings by Vincent van Gogh"

## 🛠️ Available Tools

1. **sparql_query** - Execute custom SPARQL queries
2. **search_entities** - Search for entities by name
3. **get_entity_info** - Get detailed entity information

## 📚 Resources

- **wikidata://examples/queries** - Example queries
- **wikidata://help/prefixes** - SPARQL prefix guide

## ❓ Troubleshooting

### Server not showing up in Claude?
- Check config file location: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Verify JSON syntax is valid
- Make sure you completely quit and restarted Claude Desktop

### Import errors?
```bash
pip3 install fastmcp httpx
```

### Want to test in HTTP mode?
```bash
python3 server.py --http
# Visit http://localhost:8000
```

## 📖 More Information

- **README.md** - Complete documentation
- **EXAMPLES.md** - Comprehensive query examples  
- **SETUP_INSTRUCTIONS.md** - Detailed setup guide

## 🆘 Need Help?

Run the test script to verify everything works:
```bash
python3 example_usage.py
```

Check the server logs when Claude Desktop is running to see if there are any errors.

---

**Your MCP Server Path:**
```
/Users/anr/Documents/Claude/wikidata-mcp/server.py
```

**Your Config File Location:**
```
~/Library/Application Support/Claude/claude_desktop_config.json
```
