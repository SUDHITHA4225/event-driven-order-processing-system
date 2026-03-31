import requests
import json

def test_order_flow():
    payload = {
        "user_id": "u1",
        "product_id": "p1",
        "quantity": 2
    }

    response = requests.post("http://localhost:4566/restapis/orders", json=payload)

    assert response.status_code == 202
