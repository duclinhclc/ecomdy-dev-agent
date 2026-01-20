import asyncio
import httpx
import time
import random
import statistics

# Configuration
BASE_URL = "http://localhost:8000/api/v1"
CONCURRENT_USERS = 50
TEST_DURATION_SECONDS = 10
USERNAME_PREFIX = "loadtest_user"
PASSWORD = "password123"

# Stats
latencies = []
errors = 0
successes = 0

async def user_scenario(user_id, client):
    global errors, successes
    email = f"{USERNAME_PREFIX}_{user_id}_{int(time.time())}@example.com"
    full_name = f"Load Test User {user_id}"
    
    try:
        # 1. Signup
        start_time = time.time()
        signup_payload = {
            "email": email,
            "password": PASSWORD,
            "full_name": full_name,
            "tenant_name": f"{full_name}'s Tenant"
        }
        r = await client.post(f"{BASE_URL}/auth/signup", json=signup_payload)
        if r.status_code != 200:
            # Maybe user exists, try login
            pass
        
        # 2. Login
        login_data = {
            "username": email,
            "password": PASSWORD
        }
        r = await client.post(f"{BASE_URL}/auth/login/access-token", data=login_data)
        if r.status_code != 200:
            errors += 1
            return
        
        token = r.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        latencies.append(time.time() - start_time) # Login latency
        
        # 3. Authenticated Actions Loop
        loop_end = time.time() + 5 # Run scenarios for 5 seconds per user
        while time.time() < loop_end:
            # Action A: Get Workers
            start = time.time()
            r = await client.get(f"{BASE_URL}/workers/", headers=headers)
            lat = time.time() - start
            latencies.append(lat)
            if r.status_code == 200: successes += 1
            else: errors += 1
            
            # Action B: Create Chat (Randomly)
            if random.random() < 0.2:
                start = time.time()
                r = await client.post(f"{BASE_URL}/chat/conversations", headers=headers, json={"title": "Load Test Chat"})
                lat = time.time() - start
                latencies.append(lat)
                if r.status_code == 200: successes += 1
                else: errors += 1
            
            await asyncio.sleep(random.uniform(0.1, 0.5)) # Think time

    except Exception as e:
        print(f"User {user_id} error: {e}")
        errors += 1

async def main():
    print(f"Starting Load Test: {CONCURRENT_USERS} users...")
    async with httpx.AsyncClient(timeout=10.0) as client:
        tasks = [user_scenario(i, client) for i in range(CONCURRENT_USERS)]
        start_global = time.time()
        await asyncio.gather(*tasks)
        duration = time.time() - start_global
    
    print("\n--- Load Test Results ---")
    print(f"Total Requests: {successes + errors}")
    print(f"Successes: {successes}")
    print(f"Errors: {errors}")
    print(f"Duration: {duration:.2f}s")
    print(f"RPS: {(successes + errors) / duration:.2f}")
    
    if latencies:
        print(f"Avg Latency: {statistics.mean(latencies)*1000:.2f}ms")
        print(f"P50 Latency: {statistics.median(latencies)*1000:.2f}ms")
        print(f"P95 Latency: {statistics.quantiles(latencies, n=20)[18]*1000:.2f}ms")
        print(f"Max Latency: {max(latencies)*1000:.2f}ms")
    else:
        print("No successful requests recorded.")

if __name__ == "__main__":
    asyncio.run(main())
