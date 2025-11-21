# backend/tests/test_purchases.py
import pytest

@pytest.mark.asyncio
async def test_purchase_tracks(async_client):
    # 1) Crear cliente
    customer_payload = {
        "first_name": "Buyer",
        "last_name": "User",
        "email": "buyer.user@example.com",
        "company": None,
        "address": "Street 456",
        "city": "City",
        "state": "State",
        "country": "Country",
        "postal_code": "1111",
        "phone": "987654",
        "support_rep_id": 3,  # Debe existir EmployeeId=3
    }
    resp_c = await async_client.post("/customers", json=customer_payload)
    assert resp_c.status_code == 201
    customer = resp_c.json()
    customer_id = customer["customer_id"]

    # 2) Obtener un track para comprar
    resp_t = await async_client.get("/tracks?limit=1")
    assert resp_t.status_code == 200
    tracks = resp_t.json()
    assert tracks
    track_id = tracks[0]["track_id"]

    # 3) Hacer la compra
    purchase_payload = {
        "customer_id": customer_id,
        "items": [{"track_id": track_id, "quantity": 2}],
    }
    resp_p = await async_client.post("/purchase", json=purchase_payload)
    assert resp_p.status_code == 201
    invoice = resp_p.json()

    assert invoice["customer_id"] == customer_id
    assert "invoice_id" in invoice
    assert invoice["employee"] is not None  # alguien lo ayudó
    assert len(invoice["lines"]) == 1
    assert invoice["lines"][0]["track_id"] == track_id
    assert invoice["lines"][0]["quantity"] == 2
