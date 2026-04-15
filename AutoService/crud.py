from sqlalchemy.orm import Session
from models import Client, Car, Mechanic, Service, Part, Order
from schemas import ClientCreate, CarCreate, MechanicCreate, ServiceCreate, PartCreate, OrderCreate
from typing import List, Optional

# ---------- CRUD для клиентов ----------
def get_client(db: Session, client_id: int):
    return db.query(Client).filter(Client.id == client_id).first()

def get_clients(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Client).offset(skip).limit(limit).all()

def create_client(db: Session, client: ClientCreate):
    db_client = Client(**client.model_dump())
    db.add(db_client)
    db.commit()
    db.refresh(db_client)
    return db_client

def update_client(db: Session, client_id: int, client: ClientCreate):
    db_client = get_client(db, client_id)
    if db_client:
        for key, value in client.model_dump().items():
            setattr(db_client, key, value)
        db.commit()
        db.refresh(db_client)
    return db_client

def delete_client(db: Session, client_id: int):
    db_client = get_client(db, client_id)
    if db_client:
        db.delete(db_client)
        db.commit()
        return True
    return False

# ---------- CRUD для автомобилей ----------
def get_car(db: Session, car_id: int):
    return db.query(Car).filter(Car.id == car_id).first()

def get_cars(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Car).offset(skip).limit(limit).all()

def create_car(db: Session, car: CarCreate):
    db_car = Car(**car.model_dump())
    db.add(db_car)
    db.commit()
    db.refresh(db_car)
    return db_car

def update_car(db: Session, car_id: int, car: CarCreate):
    db_car = get_car(db, car_id)
    if db_car:
        for key, value in car.model_dump().items():
            setattr(db_car, key, value)
        db.commit()
        db.refresh(db_car)
    return db_car

def delete_car(db: Session, car_id: int):
    db_car = get_car(db, car_id)
    if db_car:
        db.delete(db_car)
        db.commit()
        return True
    return False

# ---------- CRUD для механиков ----------
def get_mechanic(db: Session, mechanic_id: int):
    return db.query(Mechanic).filter(Mechanic.id == mechanic_id).first()

def get_mechanics(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Mechanic).offset(skip).limit(limit).all()

def create_mechanic(db: Session, mechanic: MechanicCreate):
    db_mechanic = Mechanic(**mechanic.model_dump())
    db.add(db_mechanic)
    db.commit()
    db.refresh(db_mechanic)
    return db_mechanic

def update_mechanic(db: Session, mechanic_id: int, mechanic: MechanicCreate):
    db_mechanic = get_mechanic(db, mechanic_id)
    if db_mechanic:
        for key, value in mechanic.model_dump().items():
            setattr(db_mechanic, key, value)
        db.commit()
        db.refresh(db_mechanic)
    return db_mechanic

def delete_mechanic(db: Session, mechanic_id: int):
    db_mechanic = get_mechanic(db, mechanic_id)
    if db_mechanic:
        db.delete(db_mechanic)
        db.commit()
        return True
    return False

# ---------- CRUD для услуг ----------
def get_service(db: Session, service_id: int):
    return db.query(Service).filter(Service.id == service_id).first()

def get_services(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Service).offset(skip).limit(limit).all()

def create_service(db: Session, service: ServiceCreate):
    db_service = Service(**service.model_dump())
    db.add(db_service)
    db.commit()
    db.refresh(db_service)
    return db_service

def update_service(db: Session, service_id: int, service: ServiceCreate):
    db_service = get_service(db, service_id)
    if db_service:
        for key, value in service.model_dump().items():
            setattr(db_service, key, value)
        db.commit()
        db.refresh(db_service)
    return db_service

def delete_service(db: Session, service_id: int):
    db_service = get_service(db, service_id)
    if db_service:
        db.delete(db_service)
        db.commit()
        return True
    return False

# ---------- CRUD для запчастей ----------
def get_part(db: Session, part_id: int):
    return db.query(Part).filter(Part.id == part_id).first()

def get_parts(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Part).offset(skip).limit(limit).all()

def create_part(db: Session, part: PartCreate):
    db_part = Part(**part.model_dump())
    db.add(db_part)
    db.commit()
    db.refresh(db_part)
    return db_part

def update_part(db: Session, part_id: int, part: PartCreate):
    db_part = get_part(db, part_id)
    if db_part:
        for key, value in part.model_dump().items():
            setattr(db_part, key, value)
        db.commit()
        db.refresh(db_part)
    return db_part

def delete_part(db: Session, part_id: int):
    db_part = get_part(db, part_id)
    if db_part:
        db.delete(db_part)
        db.commit()
        return True
    return False

# ---------- CRUD для заказов (базовые операции) ----------
def get_order(db: Session, order_id: int):
    return db.query(Order).filter(Order.id == order_id).first()

def get_orders(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Order).offset(skip).limit(limit).all()

def create_order(db: Session, order: OrderCreate):
    # Здесь можно реализовать создание заказа со всеми связанными услугами и запчастями
    pass

def update_order_status(db: Session, order_id: int, status: str):
    db_order = get_order(db, order_id)
    if db_order:
        db_order.status = status
        db.commit()
        db.refresh(db_order)
    return db_order