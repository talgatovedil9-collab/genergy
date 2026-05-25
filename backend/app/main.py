from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from .db import Base, engine, get_db
from .models import Balance, Operation, Volume, Warehouse
from .schemas import DocumentGenerateRequest, OperationIn, OperationOut, OperationUpdate, VolumeIn, WarehouseIn
from .services.documents import convert_to_pdf, render_request_doc, save_template
from .services.inventory import canonicalize_existing_volumes, log_audit, recalculate_balances, validate_non_negative_after_operation, normalize_volume_name

app = FastAPI(title="Genergy Excise ERP")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/warehouses")
def create_warehouse(payload: WarehouseIn, db: Session = Depends(get_db)):
    obj = Warehouse(name=payload.name)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@app.post("/volumes")
def create_volume(payload: VolumeIn, db: Session = Depends(get_db)):
    obj = Volume(name=payload.name, canonical=normalize_volume_name(payload.name))
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@app.get("/inventory")
def inventory(db: Session = Depends(get_db)):
    canonicalize_existing_volumes(db)
    recalculate_balances(db)
    db.commit()
    return db.execute(select(Balance)).scalars().all()


@app.post("/operations", response_model=OperationOut)
def create_operation(payload: OperationIn, db: Session = Depends(get_db)):
    op = Operation(**payload.model_dump(exclude={"actor"}), created_by=payload.actor)
    validate_non_negative_after_operation(db, op)
    db.add(op)
    db.flush()
    recalculate_balances(db)
    log_audit(db, "operation_created", op.id, {}, payload.model_dump(), payload.actor)
    db.commit()
    db.refresh(op)
    return op


@app.put("/operations/{operation_id}")
def edit_operation(operation_id: int, payload: OperationUpdate, db: Session = Depends(get_db)):
    op = db.get(Operation, operation_id)
    if not op:
        raise HTTPException(status_code=404, detail="Operation not found")
    before = {"quantity": op.quantity}
    op.quantity = payload.quantity
    recalculate_balances(db)
    validate_non_negative_after_operation(db, op)
    recalculate_balances(db)
    log_audit(db, "operation_edited", op.id, before, {"quantity": payload.quantity}, "system")
    db.commit()
    return {"ok": True}


@app.delete("/operations/{operation_id}")
def delete_operation(operation_id: int, db: Session = Depends(get_db)):
    op = db.get(Operation, operation_id)
    if not op:
        raise HTTPException(status_code=404, detail="Operation not found")
    op.deleted = True
    recalculate_balances(db)
    log_audit(db, "operation_deleted", op.id, {"deleted": False}, {"deleted": True}, "system")
    db.commit()
    return {"ok": True}


@app.post("/operations/{operation_id}/restore")
def restore_operation(operation_id: int, db: Session = Depends(get_db)):
    op = db.get(Operation, operation_id)
    if not op:
        raise HTTPException(status_code=404, detail="Operation not found")
    op.deleted = False
    recalculate_balances(db)
    log_audit(db, "operation_restored", op.id, {"deleted": True}, {"deleted": False}, "system")
    db.commit()
    return {"ok": True}


@app.get("/operations", response_model=list[OperationOut])
def list_operations(db: Session = Depends(get_db)):
    return db.execute(select(Operation).order_by(Operation.created_at.desc())).scalars().all()


@app.post("/documents/template")
def upload_template(file: UploadFile = File(...)):
    path = save_template(file)
    return {"path": path}


@app.post("/documents/generate")
def generate_doc(payload: DocumentGenerateRequest):
    docx_path = render_request_doc([r.model_dump() for r in payload.rows])
    return {"docx": docx_path}


@app.get("/documents/export/docx")
def export_docx():
    return FileResponse("./storage/exports/excise_request.docx")


@app.get("/documents/export/pdf")
def export_pdf():
    try:
        pdf_path = convert_to_pdf("./storage/exports/excise_request.docx")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF conversion failed: {e}")
    return FileResponse(pdf_path)
