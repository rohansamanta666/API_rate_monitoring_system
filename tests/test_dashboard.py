from tests.conftest import client

def test_dashboard():
    response = client.get("/dashboard/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "RateGuard Dashboard" in response.text
    assert "Total Requests" in response.text
