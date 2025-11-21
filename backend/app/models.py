from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, DateTime, Numeric, ForeignKey
from decimal import Decimal
from datetime import datetime


class Base(DeclarativeBase):
    pass


class Track(Base):
    __tablename__ = "Track"

    TrackId: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    Name: Mapped[str] = mapped_column(String(200))
    AlbumId: Mapped[int | None]
    MediaTypeId: Mapped[int]
    GenreId: Mapped[int | None]
    Composer: Mapped[str | None]
    Milliseconds: Mapped[int]
    Bytes: Mapped[int | None]
    UnitPrice: Mapped[Decimal] = mapped_column(Numeric(10, 2))  # ← ARREGLADO


class Employee(Base):
    __tablename__ = "Employee"

    EmployeeId: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    LastName: Mapped[str]
    FirstName: Mapped[str]
    Title: Mapped[str | None]
    ReportsTo: Mapped[int | None] = mapped_column(ForeignKey("Employee.EmployeeId"))

    manager: Mapped["Employee"] = relationship(
        "Employee",
        remote_side=[EmployeeId],
        backref="subordinates",
    )


class Customer(Base):
    __tablename__ = "Customer"

    CustomerId: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    FirstName: Mapped[str]
    LastName: Mapped[str]
    Company: Mapped[str | None]
    Address: Mapped[str | None]
    City: Mapped[str | None]
    State: Mapped[str | None]
    Country: Mapped[str | None]
    PostalCode: Mapped[str | None]
    Phone: Mapped[str | None]
    Fax: Mapped[str | None]
    Email: Mapped[str]
    SupportRepId: Mapped[int | None] = mapped_column(ForeignKey("Employee.EmployeeId"))

    support_rep: Mapped[Employee | None] = relationship("Employee")


class Invoice(Base):
    __tablename__ = "Invoice"

    InvoiceId: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    CustomerId: Mapped[int] = mapped_column(ForeignKey("Customer.CustomerId"))
    InvoiceDate: Mapped[datetime] = mapped_column(DateTime)  # 👈 Python datetime, SQLA DateTime en mapped_column
    BillingAddress: Mapped[str | None]
    BillingCity: Mapped[str | None]
    BillingState: Mapped[str | None]
    BillingCountry: Mapped[str | None]
    BillingPostalCode: Mapped[str | None]
    Total: Mapped[Decimal] = mapped_column(Numeric(10, 2))

    customer: Mapped["Customer"] = relationship("Customer", backref="invoices")


class InvoiceLine(Base):
    __tablename__ = "InvoiceLine"

    InvoiceLineId: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    InvoiceId: Mapped[int] = mapped_column(ForeignKey("Invoice.InvoiceId"))
    TrackId: Mapped[int] = mapped_column(ForeignKey("Track.TrackId"))
    UnitPrice: Mapped[Decimal] = mapped_column(Numeric(10, 2))  # ← ARREGLADO
    Quantity: Mapped[int]

    invoice: Mapped[Invoice] = relationship("Invoice", backref="lines")
    track: Mapped[Track] = relationship("Track")
