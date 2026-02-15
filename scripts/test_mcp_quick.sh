#!/bin/bash

# MCP Server Quick Test
# This script demonstrates how to invoke the MCP server and verify it responds to tool calls

set -e

echo "🧪 Testing MCP Server"
echo "===================="
echo ""

# Test 1: List tools
echo "📋 Test 1: Listing available tools..."
echo '{"jsonrpc": "2.0", "id": 1, "method": "tools/list"}' | \
  docker exec -i trs-mcp-server node dist/index.js 2>/dev/null | \
  jq '.result.tools[] | {name, description}' || echo "⚠️  MCP server not ready or needs stdio input"

echo ""

# Test 2: Python API (what MCP server calls)
echo "🔧 Test 2: Testing Python API (MCP server backend)..."
curl -s -X POST http://localhost:8000/ai/extract-and-validate \
  -H "Content-Type: application/json" \
  --data '{"text": "Flying to London on June 1, 2026, returning June 15. Hotel June 1-15. US passport."}' | \
  jq '{
    destination: .extraction.destination,
    dates: {
      departure: .extraction.departure_date,
      return: .extraction.return_date
    },
    validation: {
      total: .validation.total_checks,
      passed: .validation.passed_checks
    }
  }'

echo ""
echo "✅ Tests complete!"
echo ""
echo "📝 Note: MCP server runs on stdio and is designed to be invoked by:"
echo "   - AI assistants (Claude Desktop)"
echo "   - MCP SDK clients"
echo "   - Docker exec commands with stdin pipe"
