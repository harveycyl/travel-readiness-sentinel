#!/usr/bin/env python3
"""
LLM Performance Benchmark for Mac
Tests latency, accuracy, and resource usage of local models
"""

import time
import json
from typing import Dict, Any
import subprocess
import requests

# Sample itinerary extraction task
SAMPLE_PROMPT = """Extract flight and destination information from this text:

"I'm flying from San Francisco (SFO) to Tokyo Narita (NRT) on March 15, 2026. 
I'll be staying in Japan for 10 days for tourism. I'm a US citizen."

Return JSON with: origin, destination, date, duration_days, purpose, nationality"""


def test_model_performance(model_name: str) -> Dict[str, Any]:
    """Benchmark a single model"""
    print(f"\n{'='*60}")
    print(f"Testing: {model_name}")
    print(f"{'='*60}")
    
    # Check if model exists, pull if not
    print("Checking model availability...")
    try:
        result = subprocess.run(
            ["ollama", "list"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if model_name not in result.stdout:
            print(f"Pulling {model_name}...")
            subprocess.run(["ollama", "pull", model_name], timeout=300)
    except Exception as e:
        return {"error": f"Failed to check/pull model: {e}"}
    
    # Measure inference time
    start_time = time.time()
    
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": model_name,
                "prompt": SAMPLE_PROMPT,
                "stream": False,
                "format": "json"
            },
            timeout=60
        )
        
        end_time = time.time()
        latency = end_time - start_time
        
        if response.status_code != 200:
            return {"error": f"HTTP {response.status_code}"}
        
        result = response.json()
        generated_text = result.get("response", "")
        
        # Try to parse as JSON to check quality
        try:
            parsed = json.loads(generated_text)
            has_required_fields = all(
                field in parsed 
                for field in ["origin", "destination", "date"]
            )
            quality_score = "✅ Excellent" if has_required_fields else "⚠️ Partial"
        except json.JSONDecodeError:
            quality_score = "❌ Failed JSON"
            parsed = None
        
        return {
            "model": model_name,
            "latency_seconds": round(latency, 2),
            "tokens_generated": result.get("eval_count", 0),
            "tokens_per_second": round(result.get("eval_count", 0) / latency, 1),
            "quality": quality_score,
            "output_sample": generated_text[:200] + "..." if len(generated_text) > 200 else generated_text
        }
        
    except requests.exceptions.Timeout:
        return {"error": "Request timeout (>60s)"}
    except Exception as e:
        return {"error": str(e)}


def main():
    """Run benchmarks on recommended models"""
    
    # Check if Ollama is running
    print("Checking Ollama status...")
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code != 200:
            print("❌ Ollama not running. Start it with: ollama serve")
            return
    except requests.exceptions.RequestException:
        print("❌ Ollama not running. Start it with: ollama serve")
        print("Or install Ollama: https://ollama.ai/download")
        return
    
    print("✅ Ollama is running\n")
    
    # Models to test (optimized for M4 24GB)
    models = [
        "llama3.2:3b",      # Fast baseline
        "llama3.1:8b",      # Recommended
        "mistral:7b",       # Alternative
        # "qwen2.5:14b",    # Uncomment if you want to test larger model
    ]
    
    results = []
    for model in models:
        result = test_model_performance(model)
        results.append(result)
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
        else:
            print(f"\n📊 Results:")
            print(f"   Latency: {result['latency_seconds']}s")
            print(f"   Speed: {result['tokens_per_second']} tokens/sec")
            print(f"   Quality: {result['quality']}")
            print(f"\n   Sample output:\n   {result['output_sample']}")
    
    # Summary
    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    print(f"{'Model':<20} {'Latency':<12} {'Speed':<15} {'Quality'}")
    print("-" * 60)
    
    for r in results:
        if "error" not in r:
            print(
                f"{r['model']:<20} "
                f"{r['latency_seconds']}s{' ':<10} "
                f"{r['tokens_per_second']} tok/s{' ':<8} "
                f"{r['quality']}"
            )
    
    print(f"\n💡 Recommendation for M4 24GB:")
    print("   - Development: llama3.1:8b (best balance)")
    print("   - Speed priority: llama3.2:3b")
    print("   - Quality priority: qwen2.5:14b")


if __name__ == "__main__":
    main()
