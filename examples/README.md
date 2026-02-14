# Travel Readiness Sentinel - Example Files

This directory contains example files demonstrating different scenarios for the Travel Readiness Sentinel system.
All examples are ready to use with both CLI and API modes of the Travel Readiness Sentinel.

---

## 🆕 Free Text Input (LLM Extraction)

**New in Phase 1**: You can now submit **unstructured text** (like emails or messages) and the LLM will automatically extract travel information!

### Example Text Files

- **[sample_text_tokyo.txt](file:///Users/harveylam/Documents/travel-check/examples/sample_text_tokyo.txt)** - Casual travel plan description
- **[sample_text_paris.txt](file:///Users/harveylam/Documents/travel-check/examples/sample_text_paris.txt)** - Email-style travel info

### API Usage

```bash
# Extract structured data from free text
curl -X POST http://localhost:8000/ai/extract \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Flying from San Francisco to Tokyo on March 15, 2026. Staying 10 days, hotel from March 15-25. US citizen, tourism."
  }'

# Extract AND validate in one call
curl -X POST http://localhost:8000/ai/extract-and-validate \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Flying from San Francisco to Tokyo on March 15, 2026. Staying 10 days, hotel from March 15-25. US citizen, tourism."
  }'
```

### Test Script

Run the included test script to see LLM extraction in action:

```bash
./examples/test_llm_api.sh
```

**What it does**:
1. Sends unstructured text to `/ai/extract`
2. LLM extracts: origin, destination, dates, duration, purpose
3. Returns structured JSON ready for validation

---

## 📁 Directory Structure

```
examples/
├── excel/          # Excel format examples
│   ├── itinerary_template.xlsx    # ✅ Perfect example (use this as starting point)
│   ├── itinerary_wrong.xlsx       # ❌ Business logic errors 
│   └── itinerary_invalid.xlsx     # ❌ Data validation errors
└── yaml/           # YAML format examples  
    ├── itinerary.yaml              # ✅ Perfect example
    ├── itinerary_wrong.yaml        # ❌ Business logic errors
    └── itinerary_invalid.yaml      # ❌ Data validation errors
```

## 📊 Excel Examples

### ✅ `itinerary_template.xlsx` - Perfect Template
- **Use this as your starting point!**
- Contains valid Tokyo trip data
- All validation checks pass
- Clear format guidance in notes column

**Run with:**
```bash
python main.py --itinerary examples/excel/itinerary_template.xlsx
```

**Expected output:**
```
🎉 TRSS Status: READY FOR DEPARTURE
```

### ❌ `itinerary_wrong.xlsx` - Business Logic Errors
- Valid data format but poor planning
- Demonstrates alignment and coverage issues:
  - Flight arrives **after** hotel check-in
  - Flight departs **before** trip ends  
  - Hotel doesn't cover full trip duration

**Run with:**
```bash
python main.py --itinerary examples/excel/itinerary_wrong.xlsx
```

**Expected output:**
```
❌ [FAIL] Arrival Date Alignment: Flight lands on 2025-05-11, but Hotel check-in is 2025-05-10
❌ [FAIL] Full Accommodation Coverage: Gap Detected! Trip is 7 nights, but hotel is only 5 nights.
❌ [FAIL] Exit Strategy Alignment: Visa Risk! Trip ends on 2025-05-17 but flight is 2025-05-16
🚨 TRSS Status: GROUNDED (3 Critical Errors Found)
```

### ❌ `itinerary_invalid.xlsx` - Data Validation Errors  
- Missing required fields and invalid values
- Demonstrates data integrity issues:
  - Missing total duration field
  - Flight number too short
  - Missing departure date

**Run with:**
```bash
python main.py --itinerary examples/excel/itinerary_invalid.xlsx
```

**Expected output:**
```
Error processing file: Missing required trip detail: total_duration_days
```

## 📄 YAML Examples

The YAML examples contain the same scenarios as Excel but in YAML format for users comfortable with structured text files.

## 🚀 Quick Start

1. **Copy the template**: `examples/excel/itinerary_template.xlsx`
2. **Edit the "Value" column** with your trip details
3. **Run validation**: `python main.py --itinerary your_itinerary.xlsx`
4. **Fix any issues** until you see `🎉 READY FOR DEPARTURE`

## 🎯 Learning Path

1. Start with `itinerary_template.xlsx` ✅
2. Try `itinerary_wrong.xlsx` to see business logic errors ❌  
3. Try `itinerary_invalid.xlsx` to see data validation errors ❌
4. Create your own itinerary using the template!

---

## 🌐 Using Examples with the API

You can also validate these examples via the **REST API** (see main README for setup):

### Upload a File

```bash
# Upload and validate an Excel file
curl -X POST http://localhost:8000/upload \
  -F "file=@examples/excel/itinerary_template.xlsx"

# Upload and validate a YAML file
curl -X POST http://localhost:8000/upload \
  -F "file=@examples/yaml/itinerary.yaml"
```

### Interactive Testing

1. Start the API server: `uvicorn src.api:app --reload`
2. Open Swagger UI: http://localhost:8000/docs
3. Try the `/upload` endpoint with any example file
4. See structured JSON validation results

**Response Format:**
```json
{
  "status": "success",
  "destination": "Tokyo",
  "total_checks": 3,
  "passed_checks": 3,
  "failed_checks": 0,
  "checks": [
    {
      "check_name": "Arrival Date Alignment",
      "passed": true,
      "message": "Flight arrival (2025-04-10) matches hotel check-in"
    }
  ]
}
```

See the [main README](../README.md) for complete API documentation.