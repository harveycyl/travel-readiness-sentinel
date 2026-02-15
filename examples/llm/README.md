# LLM Confidence-Based Processing Matrix - Test Examples

This directory contains test cases for the confidence-based processing logic.

## Processing Matrix

| Confidence | Schema | Action | Example |
|------------|--------|--------|---------|
| **High (≥0.7)** | ✅ Valid & Complete | ✅ Process | `high-conf-valid/` |
| **High (≥0.7)** | ⚠️ Missing Fields | ⚠️ Reject with help | `high-conf-missing/` |
| **Low (<0.7)** | Any | 🛑 Block immediately | `low-conf-blocked/` |

---

## Test Cases

### ✅ Case 1: High Confidence + Valid Schema (Happy Path)

**Files**: `high-conf-valid/01-clear-plan.txt`, `02-natural-language.txt`

**Input characteristics**:
- Clear destination
- Specific dates (YYYY-MM-DD or unambiguous)
- Explicit hotel dates
- LLM confidence: ≥0.7

**Expected behavior**:
```json
{
  "extraction": {
    "destination": "Paris",
    "departure_date": "2026-05-01",
    "return_date": "2026-05-10",
    "hotel_check_in": "2026-05-01",
    "hotel_check_out": "2026-05-10",
    "confidence": 0.95
  },
  "validation": {
    "total_checks": 3,
    "passed_checks": 3,
    "failed_checks": 0,
    "confidence": 0.95,
    "checks": [...]
  },
  "success": true
}
```

**Test command**:
```bash
curl -X POST http://localhost:8000/ai/extract-and-validate \
  -H "Content-Type: application/json" \
  -d "{\"text\": \"$(cat examples/llm/high-conf-valid/01-clear-plan.txt)\"}" | jq
```

---

### ⚠️ Case 2: High Confidence + Missing Fields

**Files**: `high-conf-missing/01-vague-dates.txt`, `02-no-destination.txt`

**Input characteristics**:
- Destination clear BUT dates vague ("next month")
- OR dates clear BUT destination missing
- LLM confidence: ≥0.7 (it understands the text, just can't extract specifics)

**Expected behavior**:
```json
{
  "extraction": {
    "destination": "Barcelona",
    "departure_date": null,
    "return_date": null,
    "confidence": 0.75
  },
  "validation": {
    "note": "Missing required information: departure date, return date. Please provide these details.",
    "valid": false,
    "missing_fields": ["departure date", "return date"],
    "confidence": 0.75
  },
  "success": true
}
```

**Test command**:
```bash
curl -X POST http://localhost:8000/ai/extract-and-validate \
  -H "Content-Type: application/json" \
  -d "{\"text\": \"$(cat examples/llm/high-conf-missing/01-vague-dates.txt)\"}" | jq
```

---

### 🛑 Case 3: Low Confidence (Block Immediately)

**Files**: `low-conf-blocked/01-very-vague.txt`, `02-ambiguous-context.txt`

**Input characteristics**:
- Extremely vague ("maybe", "thinking about")
- No concrete details
- Ambiguous context (business vs personal)
- LLM confidence: <0.7

**Expected behavior**:
```json
{
  "extraction": {
    "destination": null,
    "departure_date": null,
    "return_date": null,
    "confidence": 0.3
  },
  "validation": {
    "note": "Low confidence (0.30). Cannot reliably extract travel information. Please provide clearer details.",
    "valid": false,
    "blocked": true,
    "reason": "confidence_too_low"
  },
  "success": true
}
```

**Test command**:
```bash
curl -X POST http://localhost:8000/ai/extract-and-validate \
  -H "Content-Type: application/json" \
  -d "{\"text\": \"$(cat examples/llm/low-conf-blocked/01-very-vague.txt)\"}" | jq
```

---

## Why This Matters

### The Problem with "Just Trust the LLM"
❌ LLMs hallucinate - might confidently return wrong dates
❌ Schema validation alone isn't enough - model can be valid but useless
❌ Users need actionable feedback, not silent failures

### Our Solution
✅ **Confidence threshold**: Block if LLM isn't sure
✅ **Field validation**: Even if confident, check for required data
✅ **Helpful errors**: Tell users exactly what's missing

---

## Running the Test Suite

### Automated Test
```bash
# Run all 6 examples and compare against expected behavior
python scripts/test_confidence_matrix.py
```

### Manual Testing
```bash
# Start services
cd infrastructure/docker
docker-compose up

# Test each scenario
for file in examples/llm/**/*.txt; do
  echo "Testing: $file"
  curl -X POST http://localhost:8000/ai/extract-and-validate \
    -H "Content-Type: application/json" \
    -d "{\"text\": \"$(cat $file)\"}" | jq '.validation'
  echo "---"
done
```

---

## Expected Results Summary

| File | Destination | Dates | Confidence | Result |
|------|-------------|-------|------------|--------|
| `01-clear-plan.txt` | Paris ✅ | 2026-05-01 to 05-10 ✅ | 0.95 | ✅ Process |
| `02-natural-language.txt` | Tokyo ✅ | 2026-04-01 to 04-10 ✅ | 0.90 | ✅ Process |
| `01-vague-dates.txt` | Barcelona ✅ | ❌ Missing | 0.75 | ⚠️ Reject (missing dates) |
| `02-no-destination.txt` | ❌ Missing | 2026-06-05 ✅ | 0.70 | ⚠️ Reject (missing dest) |
| `01-very-vague.txt` | ❌ Unclear | ❌ Unclear | 0.30 | 🛑 Block (low conf) |
| `02-ambiguous-context.txt` | NYC/London? | Q3 2026? | 0.45 | 🛑 Block (low conf) |

---

## Production Considerations

1. **Confidence threshold (0.7)**: Tuned based on testing, adjust if needed
2. **Required fields**: destination + departure_date minimum
3. **Error messages**: User-facing, actionable
4. **Monitoring**: Log confidence scores for analysis
