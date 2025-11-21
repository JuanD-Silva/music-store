# backend/tests/test_customers.py
import pytest

@pytest.mark.asyncio
async def test_create_customer(async_client):
    payload = {
        "first_name": "Test",
        "last_name": "Customer",
        "email": "test.customer@example.com",
        "company": None,
        "address": "Street 123",
        "city": "City",
        "state": "State",
        "country": "Country",
        "postal_code": "0000",
        "phone": "123456",
        "support_rep_id": 3,  # Asegúrate que exista en la BD
    }

    resp = await async_client.post("/customers", json=payload)
    assert resp.status_code == 201
    data = resp.json()
    assert "customer_id" in data
    assert data["first_name"] == payload["first_name"]
    assert data["last_name"] == payload["last_name"]
    assert data["email"] == payload["email"]
