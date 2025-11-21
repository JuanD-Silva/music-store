from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app import crud, models


async def get_db(session: AsyncSession = Depends(get_session)):
    return session


async def get_customer_or_404(
    customer_id: int, session: AsyncSession = Depends(get_db)
) -> models.Customer:
    customer = await crud.get_customer(session, customer_id)
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found",
        )
    return customer
