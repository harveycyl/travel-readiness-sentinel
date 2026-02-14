# LLM Example Test Suite

This directory contains example text inputs for testing the LLM extraction and validation pipeline.

## 📁 Directory Structure

```
examples/llm/
├── pass/              ✅ All 3 validation checks pass
├── partial-fail/      ⚠️  Some validation checks fail
└── all-fail/          ❌ All or most validation checks fail
```

---

## ✅ Pass Examples (All Checks Pass)

### `complete_trip.txt`
- **Scenario**: Well-planned Tokyo vacation
- **Expected Result**: ✅✅✅ All checks pass
- **Why**: Flight dates match hotel dates, hotel covers full trip duration

### `wedding_trip.txt`  
- **Scenario**: Dubai wedding trip
- **Expected Result**: ✅✅✅ All checks pass
- **Why**: Perfect date alignment

### `business_trip.txt`
- **Scenario**: Paris business trip
- **Expected Result**: ✅✅✅ All checks pass
- **Why**: All dates properly aligned

---

## ⚠️ Partial Fail Examples (Some Checks Fail)

### `late_arrival.txt`
- **Scenario**: Barcelona trip with late check-in
- **Expected Failures**: 
  - ❌ Arrival Date Alignment (flight June 1, hotel June 2)
  - ✅ Other checks pass
- **Why**: Hotel check-in is day after flight arrival

### `short_hotel.txt`
- **Scenario**: Rome trip with early hotel checkout
- **Expected Failures**:
  - ❌ Accommodation Coverage (hotel ends July 12, trip ends July 15)
  - ✅ Other checks pass
- **Why**: Hotel doesn't cover full trip duration

### `vague_dates.txt`
- **Scenario**: Sydney trip with ambiguous return date
- **Expected Failures**:
  - ⚠️  May have issues if LLM can't extract exact return date
  - Depends on LLM interpretation of "around mid-August"

---

## ❌ All Fail Examples (Multiple/All Checks Fail)

### `misaligned_trip.txt`
- **Scenario**: Thailand trip with completely misaligned dates
- **Expected Failures**:
  - ❌ Arrival Date Alignment (flight Sept 5, hotel Sept 8)
  - ❌ Accommodation Coverage (hotel Sept 8-12, trip Sept 5-10)
  - ❌ Exit Strategy Alignment (hotel ends Sept 12, flight departs Sept 10)
- **Why**: Poor planning - dates don't align at all

### `vague_planning.txt`
- **Scenario**: Iceland trip in early planning stage
- **Expected Failures**:
  - ❌ Insufficient data for validation
  - LLM will extract very little concrete information
  - Low confidence score expected
- **Why**: No specific dates, no confirmed bookings

---

## 🧪 How to Test

### Test Single File
```bash
curl -X POST http://localhost:8000/ai/extract-and-validate \
  -H "Content-Type: application/json" \
  -d "{\"text\": \"$(cat examples/llm/pass/complete_trip.txt)\"}" \
  | python3 -m json.tool
```

### Test All Pass Examples
```bash
for file in examples/llm/pass/*.txt; do
  echo "Testing: $file"
  curl -s -X POST http://localhost:8000/ai/extract-and-validate \
    -H "Content-Type: application/json" \
    -d "{\"text\": \"$(cat $file)\"}" \
    | python3 -m json.tool | grep -E "(passed|failed)_checks"
  echo "---"
done
```

### Test Partial Fail Examples
```bash
for file in examples/llm/partial-fail/*.txt; do
  echo "Testing: $file"
  curl -s -X POST http://localhost:8000/ai/extract-and-validate \
    -H "Content-Type: application/json" \
    -d "{\"text\": \"$(cat $file)\"}" \
    | python3 -m json.tool | grep -A10 "checks"
  echo "---"
done
```

---

## 📊 What to Look For

### Successful Extraction
- `confidence`: 0.7-0.9 (LLM is confident)
- All required fields populated (origin, destination, dates)
- Validation runs with clear pass/fail results

### Partial Success
- `confidence`: 0.5-0.7 (LLM somewhat confident)
- Some fields missing (e.g., `return_date` may be null)
- Validation identifies specific alignment issues

### Failure
- `confidence`: null or very low
- Key fields missing
- "Insufficient data for validation" message

---

## 💡 Key Insights

These examples demonstrate:

1. **LLM Strengths**: Extracts explicit dates and locations well
2. **LLM Limitations**: Struggles with vague language ("around mid-August")
3. **Validation Value**: Catches date misalignments even when LLM extracts successfully
4. **Integration Working**: LLM extraction → validation → clear pass/fail results
