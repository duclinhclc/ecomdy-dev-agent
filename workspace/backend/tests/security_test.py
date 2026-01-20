import httpx
import sys

BASE_URL = "http://localhost:8000/api/v1"
CLIENT_OPTS = {"base_url": BASE_URL, "timeout": 10.0}

def get_token(email, password="password123"):
    with httpx.Client(**CLIENT_OPTS) as client:
        # Signup if needed
        client.post("/auth/signup", json={
            "email": email, "password": password, 
            "full_name": email.split("@")[0],
            "tenant_name": f"{email}_tenant"
        })
        # Login
        r = client.post("/auth/login/access-token", data={"username": email, "password": password})
        if r.status_code == 200:
            return r.json()["access_token"]
    return None

def test_tenant_isolation():
    print("\n[TEST] Tenant Isolation...")
    token_a = get_token("tenant_a_user@test.com")
    token_b = get_token("tenant_b_user@test.com")
    
    if not token_a or not token_b:
        print("[FAIL] Could not get tokens")
        return

    with httpx.Client(**CLIENT_OPTS) as client:
        # User A creates a Worker
        headers_a = {"Authorization": f"Bearer {token_a}"}
        r = client.post("/workers/", headers=headers_a, json={
            "name": "Secret Worker A",
            "role": "Analyst",
            "intelligence_level": "standard"
        })
        worker_a = r.json()
        worker_id_a = worker_a.get("id")
        print(f"User A created Worker {worker_id_a}")
        
        # User B tries to view User A's worker list - should not see it
        headers_b = {"Authorization": f"Bearer {token_b}"}
        r = client.get("/workers/", headers=headers_b)
        workers_b = r.json()
        ids_b = [w['id'] for w in workers_b]
        
        if worker_id_a in ids_b:
            print("[FAIL] User B can see User A's worker in list!")
        else:
            print("[PASS] User B cannot see User A's worker in list.")
            
        # User B tries to GET specific worker ID of A
        # Depending on implementation, this might be 404 or 403
        r = client.get(f"/workers/{worker_id_a}", headers=headers_b)
        if r.status_code in [403, 404]:
            print(f"[PASS] User B direct access to Worker A returned {r.status_code}")
        else:
             print(f"[FAIL] User B direct access to Worker A returned {r.status_code} (Expected 403/404)")

def test_password_leak():
    print("\n[TEST] Password Leak Check...")
    token = get_token("security_user@test.com")
    with httpx.Client(**CLIENT_OPTS) as client:
        r = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"}) # Assuming /me endpoint or similar exists, or checking signup response
        # Actually checking signup response from get_token helps too, but let's check current user if endpoint exists
        # Or check /users/ endpoints if admin.
        # Minimal check: Check if signup response (which returns User) contained password
        
        r = client.post("/auth/signup", json={
             "email": "leak_test@test.com", "password": "password123", 
            "full_name": "Leak", "tenant_name": "Leak"
        })
        if "password" in r.text and "password123" in r.text:
             print("[FAIL] Signup response contains plain text password!")
        else:
             print("[PASS] Signup response does not leak password.")

if __name__ == "__main__":
    try:
        test_tenant_isolation()
        test_password_leak()
    except Exception as e:
        print(f"[ERROR] Security test failed: {e}")
