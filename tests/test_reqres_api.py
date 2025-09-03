import pytest
import time
from playwright.sync_api import sync_playwright, APIRequestContext

BASE_URL = "https://reqres.in"
API_KEY = "reqres-free-v1"


@pytest.fixture(scope="session")
def api_request_context() -> APIRequestContext: # type: ignore
    with sync_playwright() as p:
        request_context = p.request.new_context(base_url=BASE_URL)
        yield request_context
        request_context.dispose()



def validate_response(start_time, response, max_time=2000):
    elapsed = (time.time() - start_time) * 1000 
    assert elapsed < max_time, f"response too slow: {elapsed:.2f} ms"
    assert response.status != 500, "Server error 500"
    print(f"response time: {elapsed:.2f} ms")


# 1. post login (positive)
def test_login_success(api_request_context: APIRequestContext):
    payload = {"email": "eve.holt@reqres.in", "password": "cityslicka"}
    start = time.time()
    response = api_request_context.post(
        "/api/login",
        headers={"Content-Type": "application/json", "x-api-key": API_KEY},
        data=payload
    )
    assert response.ok, f"login failed: {response.status}"
    validate_response(start, response)
    data = response.json()
    assert "token" in data
    print("login Token:", data["token"])


# 1b. post login (negative)
def test_login_failure(api_request_context: APIRequestContext):
    payload = {"email": "eve.holt@reqres.in"}  
    start = time.time()
    response = api_request_context.post(
        "/api/login",
        headers={"Content-Type": "application/json", "x-api-key": API_KEY},
        data=payload
    )
    validate_response(start, response)
    assert response.status == 400
    data = response.json()
    assert "error" in data
    print("negative login error:", data["error"])


# 2. post create user
def test_create_user(api_request_context: APIRequestContext):
    payload = {"name": "John Doe", "job": "Developer"}
    start = time.time()
    response = api_request_context.post(
        "/api/users",
        headers={
            "Content-Type": "application/json",
            "x-api-key": API_KEY,
            "Authorization": "Bearer dummy-token"
        },
        data=payload
    )
    assert response.ok
    validate_response(start, response)
    data = response.json()
    assert data["name"] == "John Doe"
    assert data["job"] == "Developer"
    print("Created User:", data)


# 3. get user List
def test_get_users(api_request_context: APIRequestContext):
    start = time.time()
    response = api_request_context.get(
        "/api/users",
        headers={"x-api-key": API_KEY}
    )
    assert response.ok
    validate_response(start, response)
    data = response.json()
    assert "data" in data
    assert isinstance(data["data"], list)
    print("User List Count:", len(data["data"]))


# 4. put update user
def test_update_user(api_request_context: APIRequestContext):
    payload = {"name": "John Updated", "job": "Senior Developer"}
    start = time.time()
    response = api_request_context.put(
        "/api/users/2",
        headers={"Content-Type": "application/json", "x-api-key": API_KEY},
        data=payload
    )
    assert response.ok
    validate_response(start, response)
    data = response.json()
    assert data["name"] == "John Updated"
    assert data["job"] == "Senior Developer"
    print("Updated User:", data)


# 5. delete user
def test_delete_user(api_request_context: APIRequestContext):
    start = time.time()
    response = api_request_context.delete(
        "/api/users/2",
        headers={"x-api-key": API_KEY}
    )
    validate_response(start, response)
    assert response.status in [200, 204]
    print("Delete Status:", response.status)