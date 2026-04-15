from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

# Client schemas
class ClientBase(BaseModel):
    full_name: str
    phone: str
    email: Optional[str] = None
    address: Optional[str] = None

class ClientCreate(ClientBase):
    pass

class ClientResponse(ClientBase):
    id: int
    class Config:
        from_attributes = True

# Car schemas
class CarBase(BaseModel):
    license_plate: str
    brand: str
    model: str
    year: Optional[int] = None
    vin: Optional[str] = None

class CarCreate(CarBase):
    client_id: int

class CarResponse(CarBase):
    id: int
    client_id: int
    class Config:
        from_attributes = True

# Mechanic schemas
class MechanicBase(BaseModel):
    full_name: str
    specialization: Optional[str] = None
    phone: Optional[str] = None

class MechanicCreate(MechanicBase):
    pass

class MechanicResponse(MechanicBase):
    id: int
    class Config:
        from_attributes = True

# Service schemas
class ServiceBase(BaseModel):
    name: str
    base_price: float
    estimated_hours: float = 1.0

class ServiceCreate(ServiceBase):
    pass

class ServiceResponse(ServiceBase):
    id: int
    class Config:
        from_attributes = True

# Part schemas
class PartBase(BaseModel):
    name: str
    article: Optional[str] = None
    price: float
    stock_quantity: int = 0

class PartCreate(PartBase):
    pass

class PartResponse(PartBase):
    id: int
    class Config:
        from_attributes = True

# Order schemas
class OrderServiceItem(BaseModel):
    service_id: int

class OrderPartItem(BaseModel):
    part_id: int
    quantity: int = 1

class OrderCreate(BaseModel):
    car_id: int
    mechanic_id: Optional[int] = None
    service_ids: List[int] = []
    part_items: List[OrderPartItem] = []

class OrderUpdateStatus(BaseModel):
    status: str  # OrderStatus enum as string

class OrderResponse(BaseModel):
    id: int
    created_at: datetime
    status: str
    total_amount: float
    car: CarResponse
    mechanic: Optional[MechanicResponse] = None
    services: List[ServiceResponse]
    parts: List[dict]
    class Config:
        from_attributes = True