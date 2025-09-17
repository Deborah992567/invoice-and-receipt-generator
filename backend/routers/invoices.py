from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import Invoice as InvoiceModel, Client as ClientModel, InvoiceItem as InvoiceItemModel
from schemas import InvoiceCreate, Invoice as InvoiceSchema

router = APIRouter(prefix="/invoices", tags=["invoices"])

# Generate unique invoice number
def generate_invoice_number(db: Session, prefix="INV-"):
    last_invoice = db.query(InvoiceModel).order_by(InvoiceModel.id.desc()).first()
    if not last_invoice:
        return f"{prefix}0001"
    return f"{prefix}{last_invoice.id + 1:04d}"

# Create invoice
@router.post("/", response_model=InvoiceSchema)
def create_invoice(invoice: InvoiceCreate, db: Session = Depends(get_db)):
    # Get or create client
    client = db.query(ClientModel).filter(ClientModel.name == invoice.client.name).first()
    if not client:
        client = ClientModel(
            name=invoice.client.name,
            email=invoice.client.email,
            address=invoice.client.address
        )
        db.add(client)
        db.commit()
        db.refresh(client)

    # Generate unique invoice number
    invoice_number = generate_invoice_number(db)

    # Create invoice
    db_invoice = InvoiceModel(
        invoice_number=invoice_number,
        invoice_date=invoice.invoice_date,
        due_date=invoice.due_date,
        subtotal=invoice.subtotal,
        tax=invoice.tax,
        total=invoice.total,
        notes=invoice.notes,
        client_id=client.id,
        is_paid=False
    )
    db.add(db_invoice)
    db.commit()
    db.refresh(db_invoice)

    # Add items
    for item in invoice.items:
        db_item = InvoiceItemModel(
            description=item.description,
            quantity=item.quantity,
            rate=item.rate,
            amount=item.amount,
            invoice_id=db_invoice.id
        )
        db.add(db_item)
    db.commit()
    db.refresh(db_invoice)

    return InvoiceSchema.from_orm(db_invoice)

# Mark invoice as paid by invoice number
@router.put("/by-number/{invoice_number}/pay", response_model=InvoiceSchema)
def mark_as_paid(invoice_number: str, db: Session = Depends(get_db)):
    invoice = db.query(InvoiceModel).filter(InvoiceModel.invoice_number == invoice_number).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    invoice.is_paid = True
    db.commit()
    db.refresh(invoice)
    return InvoiceSchema.from_orm(invoice)

# Get invoice by ID
@router.get("/{invoice_id}", response_model=InvoiceSchema)
def get_invoice(invoice_id: int, db: Session = Depends(get_db)):
    invoice = db.query(InvoiceModel).filter(InvoiceModel.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return InvoiceSchema.from_orm(invoice)

# Get invoice by number (allow any invoice, paid or not)
@router.get("/by-number/{invoice_number}", response_model=InvoiceSchema)
def get_invoice_by_number(invoice_number: str, db: Session = Depends(get_db)):
    invoice = db.query(InvoiceModel).filter(InvoiceModel.invoice_number == invoice_number).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return InvoiceSchema.from_orm(invoice)
