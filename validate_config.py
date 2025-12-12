#!/usr/bin/env python3
"""
Validate and fix Claude Desktop config file
"""

import json
import os
import sys
from pathlib import Path

# Determine config location
if sys.platform == "darwin":  # macOS
    config_path = Path.home() / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"
elif sys.platform == "win32":  # Windows
    config_path = Path(os.environ.get("APPDATA", "")) / "Claude" / "claude_desktop_config.json"
else:  # Linux
    config_path = Path.home() / ".config" / "Claude" / "claude_desktop_config.json"

print("=" * 70)
print("Claude Desktop Config Validator")
print("=" * 70)
print(f"\nConfig location: {config_path}")

# Check if file exists
if not config_path.exists():
    print("\n❌ Config file does not exist!")
    print("\nCreating new config file...")
    
    # Create directory if needed
    config_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Create new config
    new_config = {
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
    
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(new_config, f, indent=2, ensure_ascii=False)
    
    print("✅ Created new config file")
    print("\nPlease restart Claude Desktop")
    sys.exit(0)

# Read and validate existing config
print("\n📖 Reading config file...")

try:
    with open(config_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    print(f"File size: {len(content)} bytes")
    print(f"\nFirst 200 characters:")
    print("-" * 70)
    print(repr(content[:200]))
    print("-" * 70)
    
    # Try to parse JSON
    print("\n🔍 Validating JSON...")
    config = json.loads(content)
    print("✅ Valid JSON!")
    
    # Check structure
    print("\n🔍 Checking structure...")
    if "mcpServers" not in config:
        print("⚠️  Warning: 'mcpServers' key not found")
        config["mcpServers"] = {}
    
    # Check for wikidata server
    if "wikidata" in config.get("mcpServers", {}):
        print("✅ Wikidata server found in config")
        wikidata_config = config["mcpServers"]["wikidata"]
        print(f"   Command: {wikidata_config.get('command')}")
        print(f"   Args: {wikidata_config.get('args')}")
    else:
        print("⚠️  Warning: Wikidata server not found in config")
        print("\nWould you like to add it? (y/n): ", end="")
        response = input().strip().lower()
        
        if response == 'y':
            if "mcpServers" not in config:
                config["mcpServers"] = {}
            
            config["mcpServers"]["wikidata"] = {
                "command": "python3",
                "args": [
                    "/Users/anr/Documents/Claude/wikidata-mcp/server.py"
                ],
                "env": {}
            }
            
            # Backup original
            backup_path = str(config_path) + ".backup"
            with open(backup_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ Backed up original to: {backup_path}")
            
            # Write new config
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            print("✅ Updated config file")
    
    # Pretty print the config
    print("\n📄 Current config:")
    print("-" * 70)
    print(json.dumps(config, indent=2))
    print("-" * 70)
    
    print("\n✅ Configuration is valid!")
    print("\nTo apply changes:")
    print("  1. Quit Claude Desktop (Cmd+Q)")
    print("  2. Restart Claude Desktop")
    
except json.JSONDecodeError as e:
    print(f"\n❌ JSON Parse Error: {e}")
    print(f"   Line {e.lineno}, Column {e.colno}")
    print(f"   {e.msg}")
    
    # Show the problematic area
    lines = content.split('\n')
    if e.lineno <= len(lines):
        print(f"\n   Problematic line:")
        print(f"   {e.lineno}: {lines[e.lineno - 1]}")
    
    print("\n🔧 Attempting to fix...")
    
    # Backup original
    backup_path = str(config_path) + ".backup"
    with open(backup_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✅ Backed up original to: {backup_path}")
    
    # Create clean config
    clean_config = {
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
    
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(clean_config, f, indent=2, ensure_ascii=False)
    
    print("✅ Created new clean config file")
    print("\n⚠️  WARNING: This replaced your existing config!")
    print(f"   Your old config was saved to: {backup_path}")
    print("\nPlease restart Claude Desktop")

except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 70)
