from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.middleware.cors import CORSMiddleware

from app.database import get_session
from app import crud, schemas, models
from app.deps import get_customer_or_404

app = FastAPI(title="Chinook Online Store")

# CORS para que el frontend (React/Vite) pueda consumir la API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # en producción usa dominios específicos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/tracks", response_model=list[schemas.TrackOut])
async def list_tracks(
    search: str | None = None,
    limit: int = 50,
    offset: int = 0,
    session: AsyncSession = Depends(get_session),
):
    tracks = await crud.list_tracks(session, search, limit, offset)
    return [
        schemas.TrackOut(
            track_id=t.TrackId,
            name=t.Name,
            composer=t.Composer,
            unit_price=t.UnitPrice,
        )
        for t in tracks
    ]


@app.post("/customers", response_model=schemas.CustomerOut, status_code=201)
async def create_customer(
    data: schemas.CustomerCreate,
    session: AsyncSession = Depends(get_session),
):
    customer = await crud.create_customer(session, data)
    return schemas.CustomerOut(
        customer_id=customer.CustomerId,
        first_name=customer.FirstName,
        last_name=customer.LastName,
        email=customer.Email,
        company=customer.Company,
        address=customer.Address,
        city=customer.City,
        state=customer.State,
        country=customer.Country,
        postal_code=customer.PostalCode,
        phone=customer.Phone,
        support_rep_id=customer.SupportRepId,
    )


@app.post("/purchase", response_model=schemas.InvoiceOut, status_code=201)
async def purchase_tracks(
    payload: schemas.PurchaseRequest,
    session: AsyncSession = Depends(get_session),
):
    customer = await crud.get_customer(session, payload.customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    invoice = await crud.create_invoice(session, customer, payload.items)

    # Empleado que ayudó = SupportRep del cliente
    employee = customer.support_rep

    def build_employee_summary(emp: models.Employee | None):
        if not emp:
            return None
        return schemas.EmployeeSummary(
            employee_id=emp.EmployeeId,
            first_name=emp.FirstName,
            last_name=emp.LastName,
            title=emp.Title,
            reports_to_id=emp.ReportsTo,
        )

    lines_out: list[schemas.InvoiceLineOut] = []
    for line in invoice.lines:
        track = line.track
        line_total = line.UnitPrice * line.Quantity
        lines_out.append(
            schemas.InvoiceLineOut(
                track_id=track.TrackId,
                track_name=track.Name,
                unit_price=line.UnitPrice,
                quantity=line.Quantity,
                line_total=line_total,
            )
        )

    return schemas.InvoiceOut(
        invoice_id=invoice.InvoiceId,
        customer_id=invoice.CustomerId,
        invoice_date=invoice.InvoiceDate,
        total=invoice.Total,
        employee=build_employee_summary(employee),
        lines=lines_out,
    )


@app.get("/customers/{customer_id}/history", response_model=schemas.CustomerHistoryOut)
async def get_customer_history(
    customer: models.Customer = Depends(get_customer_or_404),
    session: AsyncSession = Depends(get_session),
):
    invoices = await crud.get_customer_invoices_with_details(session, customer.CustomerId)

    def build_employee_summary(emp: models.Employee | None):
        if not emp:
            return None
        return schemas.EmployeeSummary(
            employee_id=emp.EmployeeId,
            first_name=emp.FirstName,
            last_name=emp.LastName,
            title=emp.Title,
            reports_to_id=emp.ReportsTo,
        )

    invoices_out: list[schemas.CustomerHistoryInvoice] = []
    for invoice in invoices:
        lines_out: list[schemas.InvoiceLineOut] = []
        for line in invoice.lines:
            track = line.track
            line_total = line.UnitPrice * line.Quantity
            lines_out.append(
                schemas.InvoiceLineOut(
                    track_id=track.TrackId,
                    track_name=track.Name,
                    unit_price=line.UnitPrice,
                    quantity=line.Quantity,
                    line_total=line_total,
                )
            )

        employee = invoice.customer.support_rep
        invoices_out.append(
            schemas.CustomerHistoryInvoice(
                invoice_id=invoice.InvoiceId,
                invoice_date=invoice.InvoiceDate,
                total=invoice.Total,
                employee=build_employee_summary(employee),
                lines=lines_out,
            )
        )

    customer_out = schemas.CustomerOut(
        customer_id=customer.CustomerId,
        first_name=customer.FirstName,
        last_name=customer.LastName,
        email=customer.Email,
        company=customer.Company,
        address=customer.Address,
        city=customer.City,
        state=customer.State,
        country=customer.Country,
        postal_code=customer.PostalCode,
        phone=customer.Phone,
        support_rep_id=customer.SupportRepId,
    )

    return schemas.CustomerHistoryOut(
        customer=customer_out,
        invoices=invoices_out,
    )


@app.get("/employees/{employee_id}/hierarchy", response_model=schemas.EmployeeHierarchyOut)
async def get_employee_hierarchy(
    employee_id: int,
    session: AsyncSession = Depends(get_session),
):
    employee = await crud.get_employee(session, employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    chain = await crud.get_employee_chain(session, employee)

    def node_from_emp(emp: models.Employee) -> schemas.EmployeeHierarchyNode:
        return schemas.EmployeeHierarchyNode(
            employee_id=emp.EmployeeId,
            first_name=emp.FirstName,
            last_name=emp.LastName,
            title=emp.Title,
        )

    return schemas.EmployeeHierarchyOut(
        employee=node_from_emp(employee),
        managers_chain=[node_from_emp(e) for e in chain],
    )

@app.get("/employees", response_model=list[schemas.EmployeeSummary])
async def list_employees(
    session: AsyncSession = Depends(get_session),
):
    employees = await crud.list_employees(session)
    return [
        schemas.EmployeeSummary(
            employee_id=e.EmployeeId,
            first_name=e.FirstName,
            last_name=e.LastName,
            title=e.Title,
            reports_to_id=e.ReportsTo,
        )
        for e in employees
    ]