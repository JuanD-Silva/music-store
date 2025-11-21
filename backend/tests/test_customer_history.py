# backend/tests/test_customer_history.py
import pytest

@pytest.mark.asyncio
async def test_customer_history_includes_invoice_and_employee(async_client):
    # 1) Crear cliente
    customer_payload = {
        "first_name": "History",
        "last_name": "User",
        "email": "history.user@example.com",
        "company": None,
        "address": "History Street",
        "city": "City",
        "state": "State",
        "country": "Country",
        "postal_code": "2222",
        "phone": "555555",
        "support_rep_id": 3,  # Debe existir
    }
    resp_c = await async_client.post("/customers", json=customer_payload)
    assert resp_c.status_code == 201
    customer = resp_c.json()
    customer_id = customer["customer_id"]

    # 2) Crear una compra
    resp_t = await async_client.get("/tracks?limit=1")
    assert resp_t.status_code == 200
    tracks = resp_t.json()
    assert tracks
    track_id = tracks[0]["track_id"]

    purchase_payload = {
        "customer_id": customer_id,
        "items": [{"track_id": track_id, "quantity": 1}],
    }
    resp_p = await async_client.post("/purchase", json=purchase_payload)
    assert resp_p.status_code == 201

    # 3) Consultar histórico
    resp_h = await async_client.get(f"/customers/{customer_id}/history")
    assert resp_h.status_code == 200
    history = resp_h.json()

    assert history["customer"]["customer_id"] == customer_id
    assert len(history["invoices"]) >= 1

    first_inv = history["invoices"][0]
    assert "employee" in first_inv
    # histórico debe reflejar quién ayudó
    assert first_inv["employee"] is not None
    assert "lines" in first_inv
    assert len(first_inv["lines"]) >= 1
