import requests
import time

print("=" * 60)
print("Testing Both API Gateway Endpoints")
print("=" * 60)

endpoints = [
    "https://79gz00ukhi.execute-api.us-east-1.amazonaws.com/dev/upload",
    "https://wi358xl0bi.execute-api.us-east-1.amazonaws.com/dev/upload"
]

for i, endpoint in enumerate(endpoints, 1):
    print(f"\n{i}. Testing: {endpoint}")
    print("-" * 60)
    
    try:
        # Test OPTIONS (CORS preflight)
        print("Testing OPTIONS (CORS)...")
        response = requests.options(endpoint, timeout=10)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("✓ CORS preflight successful")
        else:
            print(f"✗ CORS failed: {response.text}")
        
        # Test POST with minimal payload
        print("\nTesting POST with minimal payload...")
        response = requests.post(
            endpoint,
            json={"test": "data"},
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text[:200]}")
        
        if response.status_code == 200:
            print("✓ Endpoint is working!")
        elif response.status_code == 403:
            print("✗ Still getting 403 Forbidden")
        elif response.status_code == 400:
            print("✓ Endpoint reached Lambda (400 = validation error, which is expected)")
        else:
            print(f"? Unexpected status: {response.status_code}")
            
    except requests.exceptions.ConnectionError as e:
        if "NameResolutionError" in str(e) or "getaddrinfo failed" in str(e):
            print("✗ DNS not resolved yet (endpoint doesn't exist or DNS not propagated)")
        else:
            print(f"✗ Connection error: {e}")
    except Exception as e:
        print(f"✗ Error: {e}")

print("\n" + "=" * 60)
print("Test Complete")
print("=" * 60)
