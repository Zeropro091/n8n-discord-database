#!/bin/bash

# Configuration - Update these values
WEBHOOK_URL="https://your-n8n-instance.com/webhook/discord-db-add"
API_KEY="your-secret-api-key"  # Optional

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to send entry
send_entry() {
    local location=$1
    local data=$2
    local metadata=$3

    # Build JSON payload
    if [ -z "$metadata" ]; then
        payload="{\"location\": \"$location\", \"data\": \"$data\"}"
    else
        payload="{\"location\": \"$location\", \"data\": \"$data\", \"metadata\": $metadata}"
    fi

    # Send request
    if [ -n "$API_KEY" ]; then
        response=$(curl -s -X POST "$WEBHOOK_URL" \
            -H "Content-Type: application/json" \
            -H "X-API-Key: $API_KEY" \
            -d "$payload")
    else
        response=$(curl -s -X POST "$WEBHOOK_URL" \
            -H "Content-Type: application/json" \
            -d "$payload")
    fi

    echo "$response"
}

# Function to test single entry
test_single() {
    echo -e "${YELLOW}Testing single entry...${NC}"

    result=$(send_entry "Server A" "Temperature: 72°F")

    if echo "$result" | grep -q "success"; then
        echo -e "${GREEN}✅ Success!${NC}"
        echo "$result" | python3 -m json.tool 2>/dev/null || echo "$result"
    else
        echo -e "${RED}❌ Failed!${NC}"
        echo "$result"
    fi
}

# Function to test multiple entries
test_multiple() {
    echo -e "\n${YELLOW}Testing multiple entries...${NC}"

    entries=(
        "Server A|Temperature: 72°F"
        "Server B|CPU Usage: 45%"
        "Server C|Disk Usage: 82%"
        "Database|Connections: 245/500"
        "API Gateway|Requests/sec: 1250"
    )

    for i in "${!entries[@]}"; do
        IFS='|' read -ra PARTS <<< "${entries[$i]}"
        location="${PARTS[0]}"
        data="${PARTS[1]}"

        echo -n "Sending entry $((i+1))/${#entries[@]}... "
        result=$(send_entry "$location" "$data")

        if echo "$result" | grep -q "success"; then
            echo -e "${GREEN}✓${NC}"
        else
            echo -e "${RED}✗${NC}"
        fi

        # Small delay to avoid rate limits
        if [ $i -lt $((${#entries[@]} - 1)) ]; then
            sleep 1
        fi
    done

    echo -e "${GREEN}✅ Batch complete!${NC}"
}

# Function for interactive mode
interactive_mode() {
    echo -e "\n${YELLOW}Interactive mode${NC}"
    echo "Enter 'quit' to exit"
    echo ""

    while true; do
        read -p "Location: " location
        [ "$location" = "quit" ] && break

        read -p "Data: " data
        [ "$data" = "quit" ] && break

        echo "Sending: $location - $data"
        result=$(send_entry "$location" "$data")
        echo "$result" | python3 -m json.tool 2>/dev/null || echo "$result"
        echo ""
    done
}

# Main script
echo "================================================"
echo "n8n Discord Database - Test Script"
echo "================================================"
echo ""
echo "Webhook URL: $WEBHOOK_URL"
echo "API Key: $([ -n "$API_KEY" ] && echo "Configured" || echo "None")"
echo ""

# Check configuration
if [ "$WEBHOOK_URL" = "https://your-n8n-instance.com/webhook/discord-db-add" ]; then
    echo -e "${RED}⚠️  WARNING: Webhook URL not configured!${NC}"
    echo "Please edit this script and set WEBHOOK_URL"
    exit 1
fi

# Parse command line arguments
case "${1:-all}" in
    single)
        test_single
        ;;
    multiple)
        test_multiple
        ;;
    interactive)
        interactive_mode
        ;;
    all)
        test_single
        test_multiple

        echo ""
        read -p "Run interactive mode? (y/n): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            interactive_mode
        fi
        ;;
    *)
        echo "Usage: $0 [single|multiple|interactive|all]"
        exit 1
        ;;
esac

echo ""
echo "================================================"
echo "Tests completed! Check your Discord channel."
echo "================================================"
