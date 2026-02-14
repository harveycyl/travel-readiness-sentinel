#!/bin/bash
# Test all LLM examples and display validation results

set -e

API_URL="http://localhost:8000/ai/extract-and-validate"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
EXAMPLES_DIR="$PROJECT_ROOT/examples/llm"

echo "========================================================"
echo "🧪 LLM Example Test Suite - All Scenarios"
echo "========================================================"
echo ""

# Function to test a file and extract results
test_file() {
    local file=$1
    local category=$2
    
    echo "Testing: $file"
    echo "Category: $category"
    echo "------------------------------------------------------"
    
    # Send request and extract key info
    response=$(cat "$file" | jq -Rs '{"text": .}' | \
        curl -s -X POST "$API_URL" \
        -H "Content-Type: application/json" \
        -d @-)
    
    # Extract validation summary
    destination=$(echo "$response" | jq -r '.extraction.destination // "N/A"')
    confidence=$(echo "$response" | jq -r '.extraction.confidence // "N/A"')
    passed=$(echo "$response" | jq -r '.validation.passed_checks // 0')
    failed=$(echo "$response" | jq -r '.validation.failed_checks // 0')
    total=$(echo "$response" | jq -r '.validation.total_checks // 0')
    
    # Display summary
    echo "📍 Destination: $destination"
    echo "🎯 Confidence: $confidence"
    echo "✅ Passed: $passed/$total"
    echo "❌ Failed: $failed/$total"
    
    # Show individual check results
    echo ""
    echo "Check Results:"
    
    # Check if we have any check results
    check_count=$(echo "$response" | jq -r '.validation.checks | length')
    
    if [ "$check_count" -eq 0 ] || [ "$check_count" == "null" ]; then
        echo "  ⚠️  Validation Skipped (Insufficient Data)"
    else
        echo "$response" | jq -r '.validation.checks[]? | "  \(if .passed then "✅" else "❌" end) \(.check_name): \(.message)"'
    fi
    
    # Show validation note if exists
    note=$(echo "$response" | jq -r '.validation.note // empty')
    if [ ! -z "$note" ]; then
        echo "  ℹ️  Note: $note"
    fi
    
    echo ""
    echo "======================================================"
    echo ""
}

# Test PASS examples
echo ""
echo "🟢 EXPECTED: ALL CHECKS PASS"
echo "========================================================"
for file in "$EXAMPLES_DIR/pass"/*.txt; do
    test_file "$file" "PASS"
done


# Test ALL-FAIL examples
echo ""
echo "🔴 EXPECTED: ALL/MOST CHECKS FAIL"
echo "========================================================"
for file in "$EXAMPLES_DIR/all-fail"/*.txt; do
    test_file "$file" "ALL-FAIL"
done

echo ""
echo "✅ All tests completed!"
