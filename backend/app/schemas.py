from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, EmailStr


# ---------- TRACKS ----------

class TrackOut(BaseModel):
    track_id: int
    name: str
    composer: str | None
    unit_price: Decimal

    class Config:
        from_attributes = True


# ---------- CUSTOMERS ----------

class CustomerBase(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    company: str | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    country: str | None = None
    postal_code: str | None = None
    phone: str | None = None
    support_rep_id: int | None = None


class CustomerCreate(CustomerBase):
    pass


class CustomerOut(CustomerBase):
    customer_id: int

    class Config:
        from_attributes = True


# ---------- PURCHASE / INVOICE ----------

class PurchaseItem(BaseModel):
    track_id: int
    quantity: int = 1


class PurchaseRequest(BaseModel):
    customer_id: int
    items: list[PurchaseItem]


class InvoiceLineOut(BaseModel):
    track_id: int
    track_name: str
    unit_price: Decimal
    quantity: int
    line_total: Decimal


class EmployeeSummary(BaseModel):
    employee_id: int
    first_name: str
    last_name: str
    title: str | None = None
    reports_to_id: int | None = None


class InvoiceOut(BaseModel):
    invoice_id: int
    customer_id: int
    invoice_date: datetime
    total: Decimal
    employee: EmployeeSummary | None
    lines: list[InvoiceLineOut]


class CustomerHistoryInvoice(BaseModel):
    invoice_id: int
    invoice_date: datetime
    total: Decimal
    employee: EmployeeSummary | None
    lines: list[InvoiceLineOut]


class CustomerHistoryOut(BaseModel):
    customer: CustomerOut
    invoices: list[CustomerHistoryInvoice]


# ---------- EMPLOYEE HIERARCHY ----------

class EmployeeHierarchyNode(BaseModel):
    employee_id: int
    first_name: str
    last_name: str
    title: str | None = None


class EmployeeHierarchyOut(BaseModel):
    employee: EmployeeHierarchyNode
    managers_chain: list[EmployeeHierarchyNode]
