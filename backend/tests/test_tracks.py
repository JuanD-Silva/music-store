# backend/tests/test_tracks.py
import pytest

@pytest.mark.asyncio
async def test_list_tracks_basic(async_client):
    resp = await async_client.get("/tracks?limit=5")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) <= 5
    if data:
        first = data[0]
        assert "track_id" in first
        assert "name" in first
        assert "unit_price" in first


@pytest.mark.asyncio
async def test_list_tracks_search(async_client):
    # Cambia el término si quieres algo que exista seguro
    resp = await async_client.get("/tracks", params={"search": "Love", "limit": 10})
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    # No validamos contenido exacto, solo que responda ok
