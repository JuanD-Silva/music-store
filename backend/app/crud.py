from decimal import Decimal
from typing import Sequence

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload


from app import models, schemas


# ---- TRACKS ----

async def list_tracks(session: AsyncSession, search: str | None = None, limit: int = 50, offset: int = 0) -> Sequence[models.Track]:
    stmt = select(models.Track)
    if search:
        like = f"%{search}%"
        stmt = stmt.where(models.Track.Name.ilike(like))
    stmt = stmt.limit(limit).offset(offset)
    result = await session.execute(stmt)
    return result.scalars().all()


# ---- CUSTOMERS ----

async def create_customer(session: AsyncSession, data: schemas.CustomerCreate) -> models.Customer:
    customer = models.Customer(
        FirstName=data.first_name,
        LastName=data.last_name,
        Email=str(data.email),
        Company=data.company,
        Address=data.address,
        City=data.city,
        State=data.state,
        Country=data.country,
        PostalCode=data.postal_code,
        Phone=data.phone,
        SupportRepId=data.support_rep_id,
    )
    session.add(customer)
    await session.commit()
    await session.refresh(customer)
    return customer


async def get_customer(session: AsyncSession, customer_id: int) -> models.Customer | None:
    stmt = (
        select(models.Customer)
        .options(selectinload(models.Customer.support_rep))  # 👈 precarga empleado
        .where(models.Customer.CustomerId == customer_id)
    )
    result = await session.execute(stmt)
    return result.scalar_one_or_none()



# ---- EMPLOYEES / HIERARCHY ----

async def get_employee(session: AsyncSession, employee_id: int) -> models.Employee | None:
    result = await session.execute(
        select(models.Employee).where(models.Employee.EmployeeId == employee_id)
    )
    return result.scalar_one_or_none()


async def get_employee_chain(session: AsyncSession, employee: models.Employee) -> list[models.Employee]:
    chain: list[models.Employee] = []
    current = employee
    while current.ReportsTo is not None:
        result = await session.execute(
            select(models.Employee).where(models.Employee.EmployeeId == current.ReportsTo)
        )
        manager = result.scalar_one_or_none()
        if not manager:
            break
        chain.append(manager)
        current = manager
    return chain


# ---- PURCHASE / INVOICE ----

async def create_invoice(
    session: AsyncSession,
    customer: models.Customer,
    items: list[schemas.PurchaseItem],
) -> models.Invoice:
    # 1. Obtener tracks
    track_ids = [item.track_id for item in items]
    result = await session.execute(
        select(models.Track).where(models.Track.TrackId.in_(track_ids))
    )
    tracks_map = {t.TrackId: t for t in result.scalars().all()}

    # 2. Calcular total
    total = Decimal("0.00")
    for item in items:
        track = tracks_map.get(item.track_id)
        if not track:
            continue
        line_total = Decimal(track.UnitPrice) * item.quantity
        total += line_total

    from datetime import datetime

    invoice = models.Invoice(
        CustomerId=customer.CustomerId,
        InvoiceDate=datetime.utcnow(),
        BillingAddress=customer.Address,
        BillingCity=customer.City,
        BillingState=customer.State,
        BillingCountry=customer.Country,
        BillingPostalCode=customer.PostalCode,
        Total=total,
    )
    session.add(invoice)
    await session.flush()  # para tener InvoiceId

    # 3. Crear líneas
    for item in items:
        track = tracks_map.get(item.track_id)
        if not track:
            continue
        line = models.InvoiceLine(
            InvoiceId=invoice.InvoiceId,
            TrackId=track.TrackId,
            UnitPrice=track.UnitPrice,
            Quantity=item.quantity,
        )
        session.add(line)

    await session.commit()

    # 4. Volver a consultar la factura con TODAS las relaciones necesarias
    stmt = (
        select(models.Invoice)
        .options(
            # Cargar líneas y su track
            selectinload(models.Invoice.lines)
            .selectinload(models.InvoiceLine.track),
            # Cargar cliente y su empleado de soporte
            selectinload(models.Invoice.customer)
            .selectinload(models.Customer.support_rep),
        )
        .where(models.Invoice.InvoiceId == invoice.InvoiceId)
    )
    result = await session.execute(stmt)
    invoice_loaded = result.scalar_one()

    return invoice_loaded


async def get_customer_invoices_with_details(
    session: AsyncSession, customer_id: int
) -> list[models.Invoice]:
    stmt = (
        select(models.Invoice)
        .options(
            # Cargar líneas de la factura
            selectinload(models.Invoice.lines)
            .selectinload(models.InvoiceLine.track),  # y el track de cada línea

            # Cargar el cliente y su empleado de soporte
            selectinload(models.Invoice.customer)
            .selectinload(models.Customer.support_rep),
        )
        .where(models.Invoice.CustomerId == customer_id)
        .order_by(models.Invoice.InvoiceDate.desc())
    )

    result = await session.execute(stmt)
    invoices = result.scalars().unique().all()
    return invoices

async def list_employees(session: AsyncSession) -> list[models.Employee]:
    stmt = select(models.Employee).order_by(
        models.Employee.LastName,
        models.Employee.FirstName,
    )
    result = await session.execute(stmt)
    return result.scalars().all()