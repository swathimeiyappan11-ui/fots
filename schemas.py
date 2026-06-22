from pydantic import BaseModel,model_validator
from datetime import datetime
from typing import Optional
from models import *


class CustomerCreate(BaseModel):
    name: str
    address: Optional[str] = None
    pincode: Optional[int] = None
    landmark: Optional[str] = None
    email: str
    phone: Optional[str] = None


class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    pincode: Optional[int] = None
    landmark: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    is_active: Optional[bool] = None


class CustomerResponse(CustomerCreate):
    customer_id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ProductCreate(BaseModel):
    product_name: str
    description: Optional[str] = None
    price: float
    gst: Optional[float] = 18
    discount: Optional[float] = 10
    stock_quantity: Optional[int] = 0


class ProductUpdate(BaseModel):
    price: Optional[float] = None
    gst: Optional[float] = None
    discount: Optional[float] = None
    stock_quantity: Optional[int] = None


class ProductResponse(ProductCreate):
    product_id: int
    total_amount: Optional[float] = None

    class Config:
        from_attributes = True

class WarehouseCreate(BaseModel):
    product_id: int
    

class WarehouseUpdate(BaseModel):
    pick_and_pack: Optional[bool] = None


class WarehouseResponse(BaseModel):
    warehouse_id: int
    product_id: int
    pick_and_pack: bool

    class Config:
        from_attributes = True

class PaymentCreate(BaseModel):
    customer_id: int
    product_id: Optional[int] = None
    product_quantity: Optional[int] = None
    ##
    cart_id:Optional[int] = None
    payment_method: PaymentMethod
###
    @model_validator(mode="after")
    def validate_order_type(self):

        if self.product_id and self.cart_id:
            raise ValueError("Use either product_id or cart_id")

        if not self.product_id and not self.cart_id:
            raise ValueError("Provide product_id or cart_id")

        if self.product_id and not self.product_quantity:
            raise ValueError("product_quantity is required")
        return self
    
class PaymentUpdate(BaseModel):
    payment_status: Optional[PaymentStatus] = None
    transaction_id: Optional[str] = None
    msg: Optional[str] = None


class PaymentResponse(BaseModel):
    payment_id: int
    customer_id: int
    product_id: Optional[int] = None
    cart_id:Optional[int] = None
    product_quantity: Optional[int] = None
    total_price: float
    payment_method: PaymentMethod
    payment_status: PaymentStatus
    transaction_id: Optional[str] = None
    msg: Optional[str] = None
    payment_at: datetime

    class Config:
        from_attributes = True


class OrderCreate(BaseModel):
    payment_id: int
    customer_id: int
    product_id:Optional[int] = None
    total_price: float


class OrderUpdate(BaseModel):
    order_status: Optional[OrderStatus] = None


class OrderResponse(BaseModel):
    order_id: int
    payment_id: int
    customer_id: int
    product_id:Optional[int] = None
    total_price: float
    order_status: OrderStatus
    order_date: datetime

    class Config:
        from_attributes = True


# Returned right after successful payment+order creation
class OrderPlacedResponse(BaseModel):
    message: str
    order_id: int
    payment_id: int
    order_status: OrderStatus
    payment_status: PaymentStatus


#cart
class CartCreate(BaseModel):
    customer_id: int

class CartResponse(BaseModel):
    cart_id : int
    customer_id : int
    created_at : datetime

    class Config:
        from_attributes = True

#cartitems
class CartItemsCreate(BaseModel):
    cart_id : int
    product_id : int
    quantity : int

class CartItemsResponse(BaseModel):
    cart_items_id : int
    cart_id : int
    product_id : int
    quantity : int
    created_at : datetime

    class Config:
        from_attributes = True

#tracking
class TrackingCreate(BaseModel):
    order_id: int
    tracking_code : str


class TrackingUpdate(BaseModel):
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    current_status: Optional[OrderStatus] = None
    shipped_date: Optional[datetime] = None
    delivered_date: Optional[datetime] = None


class TrackingResponse(BaseModel):
    tracking_id: int
    order_id: int
    tracking_code : str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    current_status: OrderStatus
    shipped_date: Optional[datetime] = None
    delivered_date: Optional[datetime] = None
    updated_at: datetime

    class Config:
        from_attributes = True


class ReturnCreate(BaseModel):
    order_id: int
    customer_id: int
    reason: str


class ReturnUpdate(BaseModel):
    return_status: Optional[ReturnStatus] = None


class ReturnResponse(ReturnCreate):
    return_id: int
    return_status: ReturnStatus
    requested_at: datetime

    class Config:
        from_attributes = True


class ReviewCreate(BaseModel):
    customer_id: int
    product_id: int
    review: Optional[str] = None
    ratings: int


class ReviewUpdate(BaseModel):
    review: Optional[str] = None
    ratings: Optional[int] = None
    is_active: Optional[bool] = None

class ReviewResponse(ReviewCreate):
    review_id: int
    is_active: Optional[bool] = None

    class Config:
        from_attributes = True