#!/bin/bash
# Example: Test LLM extraction with free text

echo "🤖 Testing LLM Extraction API"
echo "================================"
echo ""

# Example 1: Tokyo trip
echo "📝 Example 1: Tokyo Trip"
curl -s -X POST http://localhost:8000/ai/extract \
  -H "Content-Type: application/json" \
  -d @- << 'EOF' | python3 -m json.tool
{
  "text": "I'm planning a trip to Tokyo, Japan. Flying out from San Francisco on March 15, 2026, and coming back on March 25, 2026. That's 10 days total. Hotel booked from March 15 to March 25. US citizen, tourism."
}
EOF

echo ""
echo "================================"
echo ""

# Example 2: Paris trip
echo "📝 Example 2: Paris Trip"  
curl -s -X POST http://localhost:8000/ai/extract \
  -H "Content-Type: application/json" \
  -d @- << 'EOF' | python3 -m json.tool
{
  "text": "Flying from NYC to Paris on April 1st, 2026. Staying 2 weeks, returning April 15th. Hotel from April 1-15. Business trip, Canadian citizen."
}
EOF

echo ""
echo "================================"
echo "✅ Done! LLM extracted structured data from free text."
