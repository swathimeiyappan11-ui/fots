from sqlalchemy import Column, Integer, String, Boolean, Text, Numeric, Float, ForeignKey, DateTime, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime,timezone
from database import Base
from enum import Enum


class OrderStatus(str, Enum):
    PLACED = "PLACED"
    CONFIRMED = "CONFIRMED"
    SHIPPED = "SHIPPED"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"
    RETURNED = "RETURNED"


class PaymentMethod(str, Enum):
    GPAY = "GPAY"
    UPI = "UPI"
    NET_BANKING = "NET_BANKING"
    CASH_ON_DELIVERY = "CASH_ON_DELIVERY"


class PaymentStatus(str, Enum):
    PENDING = "PENDING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    REFUND = "REFUND"


class ReturnStatus(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class Customer(Base):
    __tablename__ = "customers"

    customer_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    address = Column(String(255))
    pincode = Column(Integer)
    landmark = Column(String(100))
    email = Column(String(100), unique=True, index=True, nullable=False)
    phone = Column(String(15))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    carts = relationship("Cart", back_populates="customer")
    payments = relationship("Payment", back_populates="customer")
    
    
class Product(Base):
    __tablename__ = "products"

    product_id = Column(Integer, primary_key=True, index=True)
    product_name = Column(String(150), nullable=False)
    description = Column(Text)
    price = Column(Float, nullable=False)
    gst = Column(Numeric(5, 2), default=18)
    discount = Column(Numeric(5, 2), default=10)
    total_amount = Column(Float)
    stock_quantity = Column(Integer, default=0)
    cart_items = relationship("CartItem",  back_populates="product")
    orders = relationship("Order", back_populates="product")

class Warehouse(Base):
    __tablename__ = "warehouses"

    warehouse_id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.product_id"))
    pick_and_pack = Column(Boolean, default=False)
    


class Payment(Base):
    __tablename__ = "payments"

    payment_id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.customer_id"))
    product_id = Column(Integer, ForeignKey("products.product_id"),nullable=True)
    cart_id=Column(Integer, ForeignKey("carts.cart_id"),nullable=True)
    product_quantity = Column(Integer, nullable=True)
    total_price = Column(Float, nullable=False)
    payment_method = Column(SQLEnum(PaymentMethod), nullable=False)
    payment_status = Column(SQLEnum(PaymentStatus), default=PaymentStatus.PENDING)
    transaction_id = Column(String(100), nullable=True)
    msg = Column(Text)
    payment_at = Column(DateTime, default=datetime.utcnow)
    customer = relationship("Customer", back_populates="payments")

class Order(Base):
    __tablename__ = "orders"

    order_id = Column(Integer, primary_key=True, index=True)
    payment_id = Column(Integer, ForeignKey("payments.payment_id"))
    customer_id = Column(Integer, ForeignKey("customers.customer_id"))
   ###
    product_id = Column(Integer, ForeignKey("products.product_id"))
   ####
    total_price = Column(Float, nullable=False)
    order_status = Column(SQLEnum(OrderStatus), default=OrderStatus.CONFIRMED)
    order_date = Column(DateTime, default=datetime.utcnow)
    product = relationship("Product", back_populates="orders")

class Cart(Base):
    __tablename__ = "carts"

    cart_id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.customer_id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    items = relationship("CartItem", back_populates="cart", cascade="all, delete")
    customer = relationship("Customer", back_populates="carts")

class CartItem(Base):
    __tablename__ = "cart_items"

    cart_items_id = Column(Integer, primary_key=True, index=True)
    cart_id = Column(Integer, ForeignKey("carts.cart_id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.product_id"))
    quantity = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    cart = relationship("Cart", back_populates="items")
    product = relationship("Product",back_populates="cart_items")
    

class Tracking(Base):
    __tablename__ = "tracking"

    tracking_id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.order_id"))
    tracking_code = Column(String(100), unique=True)
    latitude = Column(Float)
    longitude = Column(Float)
    current_status = Column(SQLEnum(OrderStatus), default=OrderStatus.PLACED)
    shipped_date = Column(DateTime(timezone=True), nullable=True)
    delivered_date = Column(DateTime(timezone=True), nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Return(Base):
    __tablename__ = "returns"

    return_id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.order_id"))
    customer_id = Column(Integer, ForeignKey("customers.customer_id"))
    reason = Column(Text)
    return_status = Column(SQLEnum(ReturnStatus), default=ReturnStatus.PENDING)
    requested_at = Column(DateTime, default=datetime.utcnow)
    

class Review(Base):
    __tablename__ = "reviews"

    review_id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.customer_id"))
    product_id = Column(Integer, ForeignKey("products.product_id"))
    review = Column(Text)
    ratings = Column(Integer)
    is_active = Column(Boolean, default=True)