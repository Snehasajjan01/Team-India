"""
Diagnostic script to check API Gateway configuration
"""
import requests
import json

# Base API URL
BASE_URL = "https://79gz00ukhi.execute-api.us-east-1.amazonaws.com/dev"

print("="*60)
print("API Gateway Diagnostic")
print("="*60)

# Test 1: Check base URL
print("\n1. Testing base URL...")
print(f"   URL: {BASE_URL}")
try:
    response = requests.get(BASE_URL, timeout=10)
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.text[:200]}")
except Exception as e:
    print(f"   Error: {e}")

# Test 2: Check /upload endpoint
print("\n2. Testing /upload endpoint...")
print(f"   URL: {BASE_URL}/upload")
try:
    response = requests.post(f"{BASE_URL}/upload", json={}, timeout=10)
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.text[:200]}")
except Exception as e:
    print(f"   Error: {e}")

# Test 3: Check with OPTIONS (CORS preflight)
print("\n3. Testing CORS preflight...")
print(f"   URL: {BASE_URL}/upload")
try:
    response = requests.options(f"{BASE_URL}/upload", timeout=10)
    print(f"   Status: {response.status_code}")
    print(f"   Headers: {dict(response.headers)}")
except Exception as e:
    print(f"   Error: {e}")

# Test 4: Try with minimal payload
print("\n4. Testing with minimal payload...")
print(f"   URL: {BASE_URL}/upload")
try:
    payload = {
        "pdf_base64": "JVBERi0xLjQK",  # Minimal PDF header
        "language": "en",
        "filename": "test.pdf"
    }
    response = requests.post(
        f"{BASE_URL}/upload",
        json=payload,
        headers={"Content-Type": "application/json"},
        timeout=10
    )
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.text}")
except Exception as e:
    print(f"   Error: {e}")

print("\n" + "="*60)
print("Diagnostic complete")
print("="*60)
