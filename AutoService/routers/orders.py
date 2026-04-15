from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from database import get_db
from models import Order, Car, Mechanic, Service, Part, OrderStatus
from schemas import OrderCreate, OrderUpdateStatus, OrderResponse, CarResponse, MechanicResponse, ServiceResponse
import schemas

router = APIRouter(prefix="/orders", tags=["orders"])

def recalc_order_total(order_id: int, db: Session):
    from models import order_service_association, order_part_association
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        return
    total = 0.0
    stmt = order_service_association.select().where(order_service_association.c.order_id == order_id)
    for row in db.execute(stmt):
        total += row.price_at_time
    stmt = order_part_association.select().where(order_part_association.c.order_id == order_id)
    for row in db.execute(stmt):
        total += row.price_at_time * row.quantity
    order.total_amount = total
    db.commit()

def get_order_response(order_id: int, db: Session):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    from models import order_service_association, order_part_association
    services_result = []
    stmt = order_service_association.select().where(order_service_association.c.order_id == order_id)
    for row in db.execute(stmt):
        service = db.query(Service).filter(Service.id == row.service_id).first()
        services_result.append(ServiceResponse.model_validate(service))
    
    parts_result = []
    stmt = order_part_association.select().where(order_part_association.c.order_id == order_id)
    for row in db.execute(stmt):
        part = db.query(Part).filter(Part.id == row.part_id).first()
        parts_result.append({
            "id": part.id,
            "name": part.name,
            "quantity": row.quantity,
            "price_at_time": row.price_at_time,
            "total": row.quantity * row.price_at_time
        })
    
    return {
        "id": order.id,
        "created_at": order.created_at,
        "status": order.status.value if hasattr(order.status, 'value') else order.status,
        "total_amount": order.total_amount,
        "car": CarResponse.model_validate(order.car),
        "mechanic": MechanicResponse.model_validate(order.mechanic) if order.mechanic else None,
        "services": services_result,
        "parts": parts_result
    }

@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(order_data: OrderCreate, db: Session = Depends(get_db)):
    car = db.query(Car).filter(Car.id == order_data.car_id).first()
    if not car:
        raise HTTPException(status_code=404, detail="Car not found")
    
    mechanic = None
    if order_data.mechanic_id:
        mechanic = db.query(Mechanic).filter(Mechanic.id == order_data.mechanic_id).first()
        if not mechanic:
            raise HTTPException(status_code=404, detail="Mechanic not found")
    
    db_order = Order(
        car_id=order_data.car_id,
        mechanic_id=order_data.mechanic_id,
        status=OrderStatus.PENDING,
        total_amount=0.0
    )
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    
    from models import order_service_association, order_part_association
    for service_id in order_data.service_ids:
        service = db.query(Service).filter(Service.id == service_id).first()
        if service:
            db.execute(order_service_association.insert().values(
                order_id=db_order.id,
                service_id=service.id,
                price_at_time=service.base_price
            ))
    
    for part_item in order_data.part_items:
        part = db.query(Part).filter(Part.id == part_item.part_id).first()
        if part and part.stock_quantity >= part_item.quantity:
            part.stock_quantity -= part_item.quantity
            db.execute(order_part_association.insert().values(
                order_id=db_order.id,
                part_id=part.id,
                quantity=part_item.quantity,
                price_at_time=part.price
            ))
    
    db.commit()
    recalc_order_total(db_order.id, db)
    db.refresh(db_order)
    return get_order_response(db_order.id, db)

@router.get("/", response_model=List[OrderResponse])
def list_orders(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    orders = db.query(Order).offset(skip).limit(limit).all()
    result = []
    for order in orders:
        result.append(get_order_response(order.id, db))
    return result

@router.get("/{order_id}", response_model=OrderResponse)
def get_order(order_id: int, db: Session = Depends(get_db)):
    return get_order_response(order_id, db)

@router.put("/{order_id}/status", response_model=OrderResponse)
def update_order_status(order_id: int, status_update: OrderUpdateStatus, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    order.status = status_update.status
    db.commit()
    db.refresh(order)
    return get_order_response(order_id, db)

@router.post("/{order_id}/add-service", response_model=OrderResponse)
def add_service_to_order(order_id: int, item: schemas.OrderServiceItem, db: Session = Depends(get_db)):
    from models import order_service_association
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    service = db.query(Service).filter(Service.id == item.service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    
    existing = db.execute(order_service_association.select().where(
        order_service_association.c.order_id == order_id,
        order_service_association.c.service_id == item.service_id
    )).first()
    if existing:
        raise HTTPException(status_code=400, detail="Service already added to this order")
    
    db.execute(order_service_association.insert().values(
        order_id=order_id,
        service_id=service.id,
        price_at_time=service.base_price
    ))
    db.commit()
    recalc_order_total(order_id, db)
    return get_order_response(order_id, db)

@router.post("/{order_id}/add-part", response_model=OrderResponse)
def add_part_to_order(order_id: int, item: schemas.OrderPartItem, db: Session = Depends(get_db)):
    from models import order_part_association
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    part = db.query(Part).filter(Part.id == item.part_id).first()
    if not part:
        raise HTTPException(status_code=404, detail="Part not found")
    if part.stock_quantity < item.quantity:
        raise HTTPException(status_code=400, detail=f"Not enough stock. Available: {part.stock_quantity}")
    
    part.stock_quantity -= item.quantity
    db.execute(order_part_association.insert().values(
        order_id=order_id,
        part_id=part.id,
        quantity=item.quantity,
        price_at_time=part.price
    ))
    db.commit()
    recalc_order_total(order_id, db)
    return get_order_response(order_id, db)