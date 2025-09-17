from pydantic import BaseModel
from typing import List, Optional
from datetime import date

class ClientBase(BaseModel):
    name: str
    email: Optional[str]
    address: Optional[str]

class ClientCreate(ClientBase):
    pass

class Client(ClientBase):
    id: int
    model_config = {
        "from_attributes": True
    }

class InvoiceItemBase(BaseModel):
    description: str
    quantity: int
    rate: float
    amount: float

class InvoiceItemCreate(InvoiceItemBase):
    pass

class InvoiceItem(InvoiceItemBase):
    id: int
    model_config = {
        "from_attributes": True
    }

class InvoiceBase(BaseModel):
    invoice_number: str
    invoice_date: date
    due_date: date
    subtotal: float
    tax: float
    total: float
    notes: Optional[str]
    client: ClientBase
    items: List[InvoiceItemBase]

class InvoiceCreate(InvoiceBase):
    pass

class Invoice(InvoiceBase):
    id: int
    is_paid: bool
    client: Client
    items: List[InvoiceItem]
    model_config = {
        "from_attributes": True
    }
