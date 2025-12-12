#!/bin/bash
# Installation script for Wikidata MCP Server with Claude Desktop

set -e  # Exit on error

echo "=========================================="
echo "Wikidata MCP Server - Installation"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Determine the Claude config directory based on OS
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    CONFIG_DIR="$HOME/Library/Application Support/Claude"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux
    CONFIG_DIR="$HOME/.config/Claude"
elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    # Windows
    CONFIG_DIR="$APPDATA/Claude"
else
    echo -e "${RED}❌ Unsupported operating system: $OSTYPE${NC}"
    exit 1
fi

CONFIG_FILE="$CONFIG_DIR/claude_desktop_config.json"

echo "Detected OS: $OSTYPE"
echo "Config directory: $CONFIG_DIR"
echo ""

# Step 1: Install Python dependencies
echo "Step 1: Installing Python dependencies..."
if command -v pip3 &> /dev/null; then
    pip3 install -r requirements.txt
    echo -e "${GREEN}✅ Dependencies installed${NC}"
else
    echo -e "${RED}❌ pip3 not found. Please install Python 3 and pip.${NC}"
    exit 1
fi
echo ""

# Step 2: Create config directory if it doesn't exist
echo "Step 2: Checking Claude Desktop config directory..."
if [ ! -d "$CONFIG_DIR" ]; then
    echo -e "${YELLOW}⚠️  Claude config directory not found. Creating it...${NC}"
    mkdir -p "$CONFIG_DIR"
    echo -e "${GREEN}✅ Created directory: $CONFIG_DIR${NC}"
else
    echo -e "${GREEN}✅ Config directory exists${NC}"
fi
echo ""

# Step 3: Handle the config file
echo "Step 3: Configuring Claude Desktop..."

if [ -f "$CONFIG_FILE" ]; then
    echo -e "${YELLOW}⚠️  Config file already exists${NC}"
    echo "Existing config found at: $CONFIG_FILE"
    echo ""
    echo "Options:"
    echo "  1) Backup existing and install new config (overwrites)"
    echo "  2) Show manual merge instructions"
    echo "  3) Skip config installation"
    read -p "Choose an option (1-3): " choice
    
    case $choice in
        1)
            BACKUP_FILE="$CONFIG_FILE.backup.$(date +%Y%m%d_%H%M%S)"
            cp "$CONFIG_FILE" "$BACKUP_FILE"
            echo -e "${GREEN}✅ Backed up to: $BACKUP_FILE${NC}"
            cp claude_desktop_config.json "$CONFIG_FILE"
            echo -e "${GREEN}✅ Installed new config${NC}"
            ;;
        2)
            echo ""
            echo "To manually merge, add this to your existing config's mcpServers section:"
            echo ""
            cat claude_desktop_config.json | grep -A 8 '"wikidata"'
            echo ""
            echo "Press Enter to continue..."
            read
            ;;
        3)
            echo "Skipping config installation"
            ;;
        *)
            echo -e "${RED}Invalid choice${NC}"
            exit 1
            ;;
    esac
else
    echo "No existing config found. Installing new config..."
    cp claude_desktop_config.json "$CONFIG_FILE"
    echo -e "${GREEN}✅ Config installed to: $CONFIG_FILE${NC}"
fi
echo ""

# Step 4: Verify installation
echo "Step 4: Verifying installation..."
if [ -f "$CONFIG_FILE" ]; then
    echo -e "${GREEN}✅ Config file exists${NC}"
    
    # Check if it's valid JSON
    if python3 -m json.tool "$CONFIG_FILE" > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Config file is valid JSON${NC}"
    else
        echo -e "${RED}❌ Config file is not valid JSON${NC}"
        exit 1
    fi
else
    echo -e "${RED}❌ Config file not found${NC}"
    exit 1
fi
echo ""

# Final instructions
echo "=========================================="
echo -e "${GREEN}Installation Complete!${NC}"
echo "=========================================="
echo ""
echo "Next steps:"
echo "  1. Quit Claude Desktop completely (Cmd+Q on macOS)"
echo "  2. Restart Claude Desktop"
echo "  3. Try asking: 'Search Wikidata for Albert Einstein'"
echo ""
echo "To test the server locally:"
echo "  python3 example_usage.py"
echo ""
echo "For more information:"
echo "  - README.md - Full documentation"
echo "  - EXAMPLES.md - Query examples"
echo "  - SETUP_INSTRUCTIONS.md - Detailed setup guide"
echo ""
echo "Config location: $CONFIG_FILE"
echo ""
