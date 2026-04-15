from sqlalchemy import Column, Integer, String, Float, ForeignKey, Enum, DateTime, Table
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from database import Base

class OrderStatus(str, enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    PAID = "paid"
    CANCELLED = "cancelled"

# Association tables
order_service_association = Table(
    "order_services",
    Base.metadata,
    Column("order_id", Integer, ForeignKey("orders.id")),
    Column("service_id", Integer, ForeignKey("services.id")),
    Column("price_at_time", Float, nullable=False)
)

order_part_association = Table(
    "order_parts",
    Base.metadata,
    Column("order_id", Integer, ForeignKey("orders.id")),
    Column("part_id", Integer, ForeignKey("parts.id")),
    Column("quantity", Integer, default=1),
    Column("price_at_time", Float, nullable=False)
)

class Client(Base):
    __tablename__ = "clients"
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    email = Column(String, nullable=True)
    address = Column(String, nullable=True)
    cars = relationship("Car", back_populates="owner", cascade="all, delete-orphan")

class Car(Base):
    __tablename__ = "cars"
    id = Column(Integer, primary_key=True, index=True)
    license_plate = Column(String, unique=True, nullable=False)
    brand = Column(String, nullable=False)
    model = Column(String, nullable=False)
    year = Column(Integer, nullable=True)
    vin = Column(String, unique=True, nullable=True)
    client_id = Column(Integer, ForeignKey("clients.id"))
    owner = relationship("Client", back_populates="cars")
    orders = relationship("Order", back_populates="car")

class Mechanic(Base):
    __tablename__ = "mechanics"
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    specialization = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    orders = relationship("Order", back_populates="mechanic")

class Service(Base):
    __tablename__ = "services"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True)
    base_price = Column(Float, nullable=False)
    estimated_hours = Column(Float, default=1.0)
    orders = relationship("Order", secondary=order_service_association, back_populates="services")

class Part(Base):
    __tablename__ = "parts"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    article = Column(String, unique=True)
    price = Column(Float, nullable=False)
    stock_quantity = Column(Integer, default=0)
    orders = relationship("Order", secondary=order_part_association, back_populates="parts")

class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    status = Column(Enum(OrderStatus), default=OrderStatus.PENDING)
    total_amount = Column(Float, default=0.0)
    car_id = Column(Integer, ForeignKey("cars.id"))
    mechanic_id = Column(Integer, ForeignKey("mechanics.id"), nullable=True)
    car = relationship("Car", back_populates="orders")
    mechanic = relationship("Mechanic", back_populates="orders")
    services = relationship("Service", secondary=order_service_association, back_populates="orders")
    parts = relationship("Part", secondary=order_part_association, back_populates="orders")