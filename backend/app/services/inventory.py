import json
import re
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from ..models import AuditLog, Balance, Operation, Volume


def normalize_volume_name(name: str) -> str:
    raw = name.lower().replace(" ", "")
    raw = raw.replace("л", "l")
    raw = re.sub(r"[^0-9a-z]", "", raw)
    return raw


def recalculate_balances(db: Session):
    db.execute(delete(Balance))
    ops = db.execute(select(Operation).where(Operation.deleted == False).order_by(Operation.created_at)).scalars().all()  # noqa: E712
    accumulator: dict[tuple[int, int], int] = {}
    for op in ops:
        if op.op_type == "incoming":
            key = (op.warehouse_id, op.volume_id)
            accumulator[key] = accumulator.get(key, 0) + op.quantity
        elif op.op_type == "writeoff":
            key = (op.warehouse_id, op.volume_id)
            accumulator[key] = accumulator.get(key, 0) - op.quantity
        elif op.op_type == "transfer":
            src = (op.warehouse_id, op.volume_id)
            dst = (op.target_warehouse_id, op.volume_id)
            accumulator[src] = accumulator.get(src, 0) - op.quantity
            accumulator[dst] = accumulator.get(dst, 0) + op.quantity

    for (warehouse_id, volume_id), quantity in accumulator.items():
        if warehouse_id is None:
            continue
        db.add(Balance(warehouse_id=warehouse_id, volume_id=volume_id, quantity=quantity))


def get_balance(db: Session, warehouse_id: int, volume_id: int) -> int:
    bal = db.execute(
        select(Balance).where(Balance.warehouse_id == warehouse_id, Balance.volume_id == volume_id)
    ).scalar_one_or_none()
    return bal.quantity if bal else 0


def validate_non_negative_after_operation(db: Session, op: Operation):
    if op.op_type in {"writeoff", "transfer"}:
        available = get_balance(db, op.warehouse_id, op.volume_id)
        if available < op.quantity:
            raise ValueError(f"Insufficient balance. Available={available}, requested={op.quantity}")


def log_audit(db: Session, action: str, operation_id: int | None, before_state: dict, after_state: dict, actor: str):
    db.add(
        AuditLog(
            action=action,
            operation_id=operation_id,
            before_state=json.dumps(before_state, ensure_ascii=False),
            after_state=json.dumps(after_state, ensure_ascii=False),
            actor=actor,
        )
    )


def canonicalize_existing_volumes(db: Session):
    for vol in db.execute(select(Volume)).scalars().all():
        vol.canonical = normalize_volume_name(vol.name)
