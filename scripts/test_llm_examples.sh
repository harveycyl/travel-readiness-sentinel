#!/bin/bash
# Test LLM Confidence-Based Processing Matrix
# Tests all 3 scenarios: high-conf-valid, high-conf-missing, low-conf-blocked

set -e

API_URL="${API_URL:-http://localhost:8000}"
EXAMPLES_DIR="examples/llm"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}LLM Confidence Matrix Test Suite${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Check if API is running
echo -e "${BLUE}Checking API availability...${NC}"
if ! curl -s "${API_URL}/health" > /dev/null 2>&1; then
    echo -e "${RED}❌ API not reachable at ${API_URL}${NC}"
    echo -e "${YELLOW}Start the API first: docker-compose up${NC}"
    exit 1
fi
echo -e "${GREEN}✅ API is running${NC}"
echo ""

PASSED=0
FAILED=0

# Function to test a file
test_file() {
    local file=$1
    local expected_scenario=$2
    
    echo -e "${BLUE}──────────────────────────────────────${NC}"
    echo -e "${BLUE}Testing: $(basename $file)${NC}"
    echo "Scenario: $expected_scenario"
    echo ""
    
    # Read file content
    TEXT=$(cat "$file")
    
    # Call API
    # Call API uses jq to construct proper JSON
    RESPONSE=$(jq -n --arg t "$TEXT" '{"text": $t}' | curl -s -X POST "${API_URL}/ai/extract-and-validate" \
        -H "Content-Type: application/json" \
        -d @-)
    
    # Extract key fields
    CONFIDENCE=$(echo "$RESPONSE" | jq -r '.extraction.confidence // 0')
    DESTINATION=$(echo "$RESPONSE" | jq -r '.extraction.destination // "null"')
    DEPARTURE=$(echo "$RESPONSE" | jq -r '.extraction.departure_date // "null"')
    RETURN=$(echo "$RESPONSE" | jq -r '.extraction.return_date // "null"')
    
    # Validation results
    VALID=$(echo "$RESPONSE" | jq -r '.validation.valid // false')
    BLOCKED=$(echo "$RESPONSE" | jq -r '.validation.blocked // false')
    PASSED_CHECKS=$(echo "$RESPONSE" | jq -r '.validation.passed_checks // 0')
    TOTAL_CHECKS=$(echo "$RESPONSE" | jq -r '.validation.total_checks // 0')
    
    echo "Extraction:"
    echo "  Confidence: $CONFIDENCE"
    echo "  Destination: $DESTINATION"
    echo "  Dates: $DEPARTURE → $RETURN"
    echo ""
    echo "Validation:"
    echo "  Valid: $VALID"
    echo "  Blocked: $BLOCKED"
    echo "  Checks: $PASSED_CHECKS/$TOTAL_CHECKS passed"
    echo ""
    
    # Verify expectations based on scenario
    SUCCESS=true
    
    case $expected_scenario in
        "high-conf-valid")
            # Should have: high confidence, all fields, passed validation
            if (( $(echo "$CONFIDENCE < 0.7" | bc -l) )); then
                echo -e "${RED}❌ FAIL: Confidence too low ($CONFIDENCE < 0.7)${NC}"
                SUCCESS=false
            fi
            if [ "$DESTINATION" = "null" ] || [ "$DEPARTURE" = "null" ] || [ "$RETURN" = "null" ]; then
                echo -e "${RED}❌ FAIL: Missing required fields${NC}"
                SUCCESS=false
            fi
            if [ "$PASSED_CHECKS" -eq 0 ] || [ "$TOTAL_CHECKS" -eq 0 ]; then
                echo -e "${RED}❌ FAIL: No validation checks ran${NC}"
                SUCCESS=false
            fi
            if [ "$BLOCKED" = "true" ]; then
                echo -e "${RED}❌ FAIL: Should not be blocked${NC}"
                SUCCESS=false
            fi
            ;;
            
        "high-conf-missing")
            # Should have: high confidence but validation rejected due to missing fields
            if (( $(echo "$CONFIDENCE < 0.7" | bc -l) )); then
                echo -e "${RED}❌ FAIL: Confidence too low ($CONFIDENCE < 0.7)${NC}"
                SUCCESS=false
            fi
            if [ "$VALID" = "true" ]; then
                echo -e "${RED}❌ FAIL: Should be rejected (missing fields)${NC}"
                SUCCESS=false
            fi
            if [ "$BLOCKED" = "true" ]; then
                echo -e "${RED}❌ FAIL: Should be rejected, not blocked${NC}"
                SUCCESS=false
            fi
            ;;
            
        "low-conf-blocked")
            # Should have: low confidence and blocked immediately
            if (( $(echo "$CONFIDENCE >= 0.7" | bc -l) )); then
                echo -e "${RED}❌ FAIL: Confidence too high ($CONFIDENCE >= 0.7)${NC}"
                SUCCESS=false
            fi
            if [ "$BLOCKED" != "true" ]; then
                echo -e "${RED}❌ FAIL: Should be blocked${NC}"
                SUCCESS=false
            fi
            ;;
    esac
    
    if [ "$SUCCESS" = true ]; then
        echo -e "${GREEN}✅ PASS${NC}"
        ((PASSED++))
    else
        echo -e "${RED}❌ FAIL${NC}"
        ((FAILED++))
    fi
    echo ""
}

# Test all scenarios
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}Scenario 1: High Confidence + Valid${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""
for file in $EXAMPLES_DIR/high-conf-valid/*.txt; do
    test_file "$file" "high-conf-valid"
done

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}Scenario 2: High Confidence + Missing${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""
for file in $EXAMPLES_DIR/high-conf-missing/*.txt; do
    test_file "$file" "high-conf-missing"
done

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}Scenario 3: Low Confidence (Blocked)${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""
for file in $EXAMPLES_DIR/low-conf-blocked/*.txt; do
    test_file "$file" "low-conf-blocked"
done

# Summary
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}Test Summary${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""
echo -e "Total Tests: $((PASSED + FAILED))"
echo -e "${GREEN}Passed: $PASSED${NC}"
echo -e "${RED}Failed: $FAILED${NC}"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✅ All tests passed!${NC}"
    exit 0
else
    echo -e "${RED}❌ Some tests failed${NC}"
    exit 1
fi
