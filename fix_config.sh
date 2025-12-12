#!/bin/bash
# Quick fix for Claude Desktop config issues

CONFIG_DIR="$HOME/Library/Application Support/Claude"
CONFIG_FILE="$CONFIG_DIR/claude_desktop_config.json"

echo "=========================================="
echo "Claude Desktop Config - Quick Fix"
echo "=========================================="
echo ""

# Create directory if it doesn't exist
if [ ! -d "$CONFIG_DIR" ]; then
    echo "Creating config directory..."
    mkdir -p "$CONFIG_DIR"
fi

# Check if config file exists
if [ -f "$CONFIG_FILE" ]; then
    echo "Existing config found. Creating backup..."
    cp "$CONFIG_FILE" "$CONFIG_FILE.backup.$(date +%Y%m%d_%H%M%S)"
    echo "✅ Backup created"
fi

echo ""
echo "Installing clean config file..."

# Use Python to create a guaranteed-valid JSON file
python3 << 'EOF'
import json
from pathlib import Path

config = {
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

config_path = Path.home() / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"
config_path.parent.mkdir(parents=True, exist_ok=True)

with open(config_path, 'w', encoding='utf-8') as f:
    json.dump(config, f, indent=2, ensure_ascii=False)
    f.write('\n')  # Add final newline

print("✅ Config file created successfully")
print(f"Location: {config_path}")
EOF

echo ""
echo "Validating config file..."
python3 validate_config.py

echo ""
echo "=========================================="
echo "✅ Fix Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "  1. Quit Claude Desktop (Cmd+Q)"
echo "  2. Restart Claude Desktop"
echo "  3. Test with: 'Search Wikidata for Albert Einstein'"
echo ""
