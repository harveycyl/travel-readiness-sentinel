#!/bin/bash
# End-to-end test of LLM extraction + validation

echo "======================================================"
echo "🧪 End-to-End Test: LLM Extraction + Validation"
echo "======================================================"
echo ""

echo "📝 Input: Unstructured text about Tokyo trip"
echo "------------------------------------------------------"
cat << 'EOF'
I'm flying from San Francisco to Tokyo on March 15, 2026.
I'll be staying in Japan for 10 days.
Hotel reservation from March 15 to March 25.
EOF
echo ""
echo "------------------------------------------------------"
echo ""
echo "🤖 Calling /ai/extract-and-validate endpoint..."
echo ""

curl -s -X POST http://localhost:8000/ai/extract-and-validate \
  -H "Content-Type: application/json" \
  -d '{
    "text": "I am flying from San Francisco to Tokyo on March 15, 2026. I will be staying in Japan for 10 days. Hotel reservation from March 15 to March 25, 2026. US citizen, tourism."
  }' | python3 -m json.tool

echo ""
echo "======================================================"
echo "✅ Test Complete"
echo "======================================================"
