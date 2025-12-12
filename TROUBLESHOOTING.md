# Troubleshooting: JSON Validation Error

## Error Message
```
"Unexpected token '/', "/Users/anr"... is not valid JSON"
```

## Common Causes

### 1. **Trailing Comma**
JSON doesn't allow trailing commas. Check for:
```json
{
  "mcpServers": {
    "wikidata": { ... },  ← This comma is OK if there's another entry
    "other": { ... },     ← This comma is NOT OK (last item)
  }
}
```

### 2. **Missing Quotes**
All keys and string values must be quoted:
```json
// ❌ Wrong
{ command: python3 }

// ✅ Correct
{ "command": "python3" }
```

### 3. **Comments**
JSON doesn't support comments:
```json
// ❌ Wrong - JSON doesn't support // comments
{
  "mcpServers": { ... }  // This will cause an error
}

// ✅ Correct - No comments
{
  "mcpServers": { ... }
}
```

### 4. **Merged Config Issues**
If you merged with existing config, check:
- All opening `{` have closing `}`
- All opening `[` have closing `]`
- Commas between items (but not after last item)

## Quick Fix Solutions

### Solution 1: Use the Fix Script (Recommended)
```bash
cd /Users/anr/Documents/Claude/wikidata-mcp
chmod +x fix_config.sh
./fix_config.sh
```

This will:
- Backup your current config
- Create a fresh, valid config
- Validate it
- Show you what to do next

### Solution 2: Use the Validator
```bash
cd /Users/anr/Documents/Claude/wikidata-mcp
python3 validate_config.py
```

This will:
- Read your current config
- Show you exactly where the error is
- Offer to fix it automatically

### Solution 3: Manual Fix

1. **Open the config file:**
   ```bash
   open ~/Library/Application\ Support/Claude/claude_desktop_config.json
   ```

2. **Replace entire contents with this:**
   ```json
   {
     "mcpServers": {
       "wikidata": {
         "command": "python3",
         "args": [
           "/Users/anr/Documents/Claude/wikidata-mcp/server.py"
         ],
         "env": {}
       }
     }
   }
   ```

3. **Save and close**

4. **Restart Claude Desktop**

### Solution 4: Copy the Minimal Config
```bash
cp /Users/anr/Documents/Claude/wikidata-mcp/claude_desktop_config_minimal.json \
   ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

## If You Have Other MCP Servers

If you need to keep other MCP servers, your config should look like:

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
      "command": "...",
      "args": ["..."]
    }
  }
}
```

**Key points:**
- Comma after `"wikidata": { ... }` because there's another item
- NO comma after the last server entry
- All keys in quotes
- All string values in quotes

## Validate Your JSON

Before saving, you can validate JSON online:
- https://jsonlint.com/
- Copy/paste your config there to check for errors

Or use command line:
```bash
python3 -m json.tool ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

If it's valid, it will print the formatted JSON. If invalid, it will show the error.

## Step-by-Step Validation

```bash
cd /Users/anr/Documents/Claude/wikidata-mcp

# 1. Check if config directory exists
ls -la ~/Library/Application\ Support/Claude/

# 2. View current config
cat ~/Library/Application\ Support/Claude/claude_desktop_config.json

# 3. Validate it
python3 -m json.tool ~/Library/Application\ Support/Claude/claude_desktop_config.json

# 4. If invalid, use the fix script
./fix_config.sh
```

## Common JSON Validation Commands

```bash
# Validate JSON
python3 -m json.tool config.json

# Validate and pretty-print
python3 -m json.tool config.json > config_formatted.json

# Check for hidden characters
cat -A config.json

# Show file encoding
file config.json
```

## Still Having Issues?

Run the comprehensive validator:
```bash
python3 validate_config.py
```

This will:
- Show you the exact error location
- Display the problematic line
- Automatically attempt to fix it
- Create a backup of your original config

## After Fixing

1. **Quit Claude Desktop completely** (⌘Q)
2. **Wait 2-3 seconds**
3. **Restart Claude Desktop**
4. **Test with:** "Search Wikidata for Albert Einstein"

If you still see errors, check Claude Desktop's logs (if available) or try running the server manually:
```bash
python3 /Users/anr/Documents/Claude/wikidata-mcp/server.py
```

Press Ctrl+C to stop the server. If you see Python errors, those need to be fixed first.
