import os
import pytest
import threading
import time
import requests
import socket
from brain_server import run_server

def get_free_port():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("", 0))
    s.listen(1)
    port = s.getsockname()[1]
    s.close()
    return port

@pytest.fixture
def server_port():
    port = get_free_port()

    server_thread = threading.Thread(target=run_server, args=(port,), daemon=True)
    server_thread.start()

    time.sleep(2)

    return port

def test_cors_default_origins(server_port):
    # Ensure ALLOWED_ORIGINS is not set
    if "ALLOWED_ORIGINS" in os.environ:
        del os.environ["ALLOWED_ORIGINS"]

    url = f"http://localhost:{server_port}/api/audit"

    # Valid default origin
    response = requests.options(url, headers={"Origin": "http://localhost:3000"})
    assert response.headers.get("Access-Control-Allow-Origin") == "http://localhost:3000"

    # Invalid origin
    response = requests.options(url, headers={"Origin": "http://evil.com"})
    assert "Access-Control-Allow-Origin" not in response.headers

def test_cors_custom_origins():
    port = get_free_port()
    os.environ["ALLOWED_ORIGINS"] = "https://my-app.com, http://localhost:8080, invalid-origin"

    server_thread = threading.Thread(target=run_server, args=(port,), daemon=True)
    server_thread.start()
    time.sleep(2)

    url = f"http://localhost:{port}/api/audit"

    # Valid custom origin
    response = requests.options(url, headers={"Origin": "https://my-app.com"})
    assert response.headers.get("Access-Control-Allow-Origin") == "https://my-app.com"

    # Invalid origin due to string matching issue (not starting with http/https)
    response = requests.options(url, headers={"Origin": "invalid-origin"})
    assert "Access-Control-Allow-Origin" not in response.headers

    # Invalid origin (not in list)
    response = requests.options(url, headers={"Origin": "http://localhost:3000"})
    assert "Access-Control-Allow-Origin" not in response.headers

    del os.environ["ALLOWED_ORIGINS"]

def test_cors_wildcard_origin():
    port = get_free_port()
    os.environ["ALLOWED_ORIGINS"] = "*"

    server_thread = threading.Thread(target=run_server, args=(port,), daemon=True)
    server_thread.start()
    time.sleep(2)

    url = f"http://localhost:{port}/api/audit"

    # Any origin should return *
    response = requests.options(url, headers={"Origin": "http://evil.com"})
    assert response.headers.get("Access-Control-Allow-Origin") == "*"

    del os.environ["ALLOWED_ORIGINS"]
