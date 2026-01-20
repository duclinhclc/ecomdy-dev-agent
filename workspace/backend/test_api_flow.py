
import requests
import sys

BASE_URL = "http://localhost:8000/api/v1"

def test_flow():
    # 1. Signup / Login
    email = "api.test@example.com"
    password = "password123"
    
    # Try Signup
    try:
        res = requests.post(f"{BASE_URL}/auth/signup", json={
            "full_name": "API Tester",
            "email": email,
            "password": password,
            "tenant_name": "API Test Workspace"
        })
        if res.status_code == 200:
            print("[PASS] Signup successful")
        elif res.status_code == 400 and "already exists" in res.text:
            print("[INFO] User already exists, proceeding to login")
        else:
            print(f"[FAIL] Signup failed: {res.text}")
            return
    except Exception as e:
        print(f"[FAIL] Signup exception: {e}")
        return

    # Login
    res = requests.post(f"{BASE_URL}/auth/login/access-token", data={
        "username": email,
        "password": password
    })
    if res.status_code != 200:
        print(f"[FAIL] Login failed: {res.text}")
        return
    
    token = res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("[PASS] Login successful, Token obtained")

    # 2. Create Worker
    worker_payload = {
        "name": "Sarah",
        "role": "Ad Specialist",
        "seniority": "mid",
        "personality": {"tone": "efficient"},
        "responsibilities": ["optimize ads"]
    }
    res = requests.post(f"{BASE_URL}/workers/", json=worker_payload, headers=headers)
    if res.status_code == 200:
        worker_id = res.json()["id"]
        print(f"[PASS] Worker created: ID {worker_id}")
    else:
        print(f"[FAIL] Worker creation failed: {res.text}")
        return

    # 3. Create Connector
    connector_payload = {
        "platform": "tiktok",
        "name": "TikTok Ads Main",
        "config": {"token": "mock"}
    }
    res = requests.post(f"{BASE_URL}/connectors/", json=connector_payload, headers=headers)
    if res.status_code == 200:
        print(f"[PASS] Connector created: {res.json()['platform']}")
    else:
        print(f"[FAIL] Connector creation failed: {res.text}")

    # 4. Chat Conversation
    chat_payload = {
        "worker_id": worker_id,
        "title": "Test Chat"
    }
    res = requests.post(f"{BASE_URL}/chat/conversations", json=chat_payload, headers=headers)
    if res.status_code == 200:
        conv_id = res.json()["id"]
        print(f"[PASS] Conversation created: ID {conv_id}")
    else:
        print(f"[FAIL] Chat creation failed: {res.text}")
        return

    print("ALL TESTS PASSED")

if __name__ == "__main__":
    test_flow()
