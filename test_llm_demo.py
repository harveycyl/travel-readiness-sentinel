#!/usr/bin/env python3
"""
Simple demo to show LLM extraction working step-by-step.
This bypasses the complex instructor library to prove the concept.
"""
import json
from openai import OpenAI

print("=" * 60)
print("🤖 LLM EXTRACTION DEMO - Step by Step")
print("=" * 60)

# Step 1: User Input (unstructured text)
user_text = """
I'm flying from San Francisco to Tokyo on March 15, 2026.
I'll be staying in Japan for 10 days for tourism.
I'm a US citizen.
"""

print("\n📥 STEP 1: User Input (Unstructured Text)")
print("-" * 60)
print(user_text.strip())

# Step 2: Connect to LLM
print("\n🔌 STEP 2: Connecting to Ollama LLM")
print("-" * 60)
client = OpenAI(
    base_url="http://ollama:11434/v1",
    api_key="ollama"
)
print("✅ Connected to: http://ollama:11434/v1")
print("✅ Model: llama3.1:8b")

# Step 3: Create extraction prompt
print("\n💬 STEP 3: Creating Extraction Prompt")
print("-" * 60)
prompt = f"""Extract travel information from this text and return ONLY a JSON object:

{user_text}

Required JSON format:
{{
  "origin": "city or country",
  "destination": "city or country",
  "departure_date": "YYYY-MM-DD",
  "return_date": "YYYY-MM-DD or null",
  "duration_days": number or null,
  "purpose": "string or null",
  "nationality": "string or null"
}}

Return ONLY the JSON, no explanation."""

print(f"Prompt length: {len(prompt)} characters")

# Step 4: Call LLM
print("\n🤔 STEP 4: LLM Processing...")
print("-" * 60)
print("Waiting for LLM response (this may take 10-30 seconds)...")

try:
    response = client.chat.completions.create(
        model="llama3.1:8b",
        messages=[
            {"role": "system", "content": "You are a data extraction assistant. Return only valid JSON."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.1,
        max_tokens=500
    )
    
    llm_output = response.choices[0].message.content
    
    print("\n✅ STEP 5: LLM Response (Raw)")
    print("-" * 60)
    print(llm_output)
    
    # Step 6: Parse JSON
    print("\n🔍 STEP 6: Parsing JSON")
    print("-" * 60)
    
    # Try to extract JSON from response
    if "```json" in llm_output:
        json_str = llm_output.split("```json")[1].split("```")[0].strip()
    elif "```" in llm_output:
        json_str = llm_output.split("```")[1].split("```")[0].strip()
    elif "{" in llm_output and "}" in llm_output:
        start = llm_output.find("{")
        end = llm_output.rfind("}") + 1
        json_str = llm_output[start:end]
    else:
        json_str = llm_output
    
    extracted_data = json.loads(json_str)
    print("✅ Extracted Data:")
    print(json.dumps(extracted_data, indent=2))
    
    # Step 7: Show what would be validated
    print("\n🎯 STEP 7: What Gets Validated")
    print("-" * 60)
    print(f"✓ Arrival Date: {extracted_data.get('departure_date', 'N/A')}")
    print(f"✓ Return Date: {extracted_data.get('return_date', 'N/A')}")
    print(f"✓ Duration: {extracted_data.get('duration_days', 'N/A')} days")
    print(f"✓ Destination: {extracted_data.get('destination', 'N/A')}")
    
    print("\n📋 These dates would then be checked against:")
    print("   1. Flight arrival matches hotel check-in?")
    print("   2. Hotel covers full trip duration?")
    print("   3. Departure flight matches trip end date?")
    
    print("\n" + "=" * 60)
    print("✅ SUCCESS! LLM extraction working!")
    print("=" * 60)

except Exception as e:
    print(f"\n❌ Error: {e}")
    print("\nMake sure:")
    print("  1. Docker is running")
    print("  2. Services are up: docker-compose ps")
    print("  3. Ollama model is loaded: docker exec trs-ollama ollama list")
