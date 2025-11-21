# backend/tests/conftest.py
import sys
from pathlib import Path

# Añadimos el directorio backend al sys.path (para poder hacer from app.main import app)
BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.main import app

import pytest_asyncio
from httpx import AsyncClient, ASGITransport   # 👈 importa ASGITransport


@pytest_asyncio.fixture
async def async_client():
    """
    Cliente HTTP asíncrono reutilizable para todos los tests.
    Usa ASGITransport porque httpx ya no acepta app= en el constructor.
    """
    transport = ASGITransport(app=app)  # 👈 aquí conectamos FastAPI
    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as ac:
        yield ac
