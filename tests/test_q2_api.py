import requests
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


def test_get_products():
    response = requests.get(
        f"{BASE_URL}/api/products"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["name"] == "Premium T-Shirt"
    assert data["price"] == 999

    print("Product API test passed!")


def test_update_cart_quantity():
    response = requests.post(
        f"{BASE_URL}/api/cart/quantity",
        json={"quantity": 2}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["quantity"] == 2
    assert data["status"] == "success"

    print("Cart API test passed!")

def test_zero_quantity():
    response = requests.post(
        f"{BASE_URL}/api/cart/quantity",
        json={"quantity": 0}
    )

    print("Zero quantity response:", response.json())

    assert response.status_code == 422


def test_negative_quantity():
    response = requests.post(
        f"{BASE_URL}/api/cart/quantity",
        json={"quantity": -5}
    )

    print("Negative quantity response:", response.json())

    assert response.status_code == 422


def test_fractional_quantity():
    response = requests.post(
        f"{BASE_URL}/api/cart/quantity",
        json={"quantity": 1.5}
    )

    print("Fractional quantity response:", response.json())

    assert response.status_code == 422


def test_string_quantity():
    response = requests.post(
        f"{BASE_URL}/api/cart/quantity",
        json={"quantity": "hello"}
    )

    print("String quantity response:", response.json())

    assert response.status_code == 422


def test_api_timeout():
    with pytest.raises(requests.exceptions.Timeout):
        requests.get(
            f"{BASE_URL}/api/slow",
            timeout=0.5
        )

    print("API timeout test passed!")


def test_network_failure():
    with pytest.raises(requests.exceptions.ConnectionError):
        requests.get(
            "http://127.0.0.1:9999/api/products",
            timeout=2
        )

    print("Network failure test passed!")


def test_api_retry():
    max_retries = 3
    attempts = 0

    while attempts < max_retries:
        attempts += 1

        try:
            response = requests.get(
                f"{BASE_URL}/api/products",
                timeout=2
            )

            if response.status_code == 200:
                break

        except requests.exceptions.RequestException:
            pass

    assert attempts <= max_retries
    assert response.status_code == 200

    print("API retry test passed!")
    print("Attempts:", attempts)


def test_retry_after_temporary_failures():
    attempts = 0

    def mock_get(url, timeout):
        nonlocal attempts
        attempts += 1

        if attempts < 3:
            raise requests.exceptions.ConnectionError(
                "Temporary network failure"
            )

        return original_get(
            f"{BASE_URL}/api/products",
            timeout=timeout
        )

    original_get = requests.get
    requests.get = mock_get

    try:
        response = None

        for _ in range(3):
            try:
                response = requests.get(
                    f"{BASE_URL}/api/products",
                    timeout=2
                )
                break
            except requests.exceptions.ConnectionError:
                continue

        assert attempts == 3
        assert response.status_code == 200

        print("Temporary failure retry test passed!")
        print("Total attempts:", attempts)

    finally:
        requests.get = original_get
