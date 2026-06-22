from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException
from sqlalchemy import select
from models import *
from schemas import *
import uuid
from datetime import datetime,timezone
from sqlalchemy.orm import selectinload

async def create_customer(db: AsyncSession, data: CustomerCreate):
    customer = Customer(**data.model_dump())
    db.add(customer)
    await db.commit()
    await db.refresh(customer)
    return customer

async def get_customers(db: AsyncSession):
    result = await db.execute(select(Customer).where(Customer.is_active == True))
    return result.scalars().all()

async def get_customer(db: AsyncSession, customer_id: int):
    result = await db.execute(
        select(Customer).where(Customer.customer_id == customer_id,Customer.is_active == True))
    return result.scalar_one_or_none()

async def update_customer(db: AsyncSession, customer_id: int, data: CustomerUpdate):
    customer = await get_customer(db, customer_id)
    if not customer:
        return None
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(customer, key, value)
    await db.commit()
    await db.refresh(customer)
    return customer
 

async def soft_delete_customer(db: AsyncSession, customer_id: int):
    customer = await get_customer(db, customer_id)
    if not customer:
        return None
    customer.is_active = False
    await db.commit()
    return customer

#product
async def create_product(db: AsyncSession, data: ProductCreate):
    total = data.price
    total += total * (data.gst / 100)
    total -= total * (data.discount / 100)
    product = Product(**data.model_dump(),total_amount=round(total, 2))
    db.add(product)
    await db.commit()
    await db.refresh(product)
    return product

async def get_products(db: AsyncSession):
    result = await db.execute(select(Product))
    return result.scalars().all()

async def get_product(db: AsyncSession, product_id: int):
    result = await db.execute(select(Product).where(Product.product_id == product_id))
    return result.scalar_one_or_none()

async def update_product(db: AsyncSession, product_id: int, data: ProductUpdate):
    product = await get_product(db, product_id)
    if not product:
        return None
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(product, key, value)
    price = product.price
    gst = product.gst
    discount = product.discount
    total = price
    total += total * (gst / 100)
    total -= total * (discount / 100)
    product.total_amount = round(total, 2)
    if product.stock_quantity==0:
        raise HTTPException(status_code=404, detail="Out of Stock")
    await db.commit()
    await db.refresh(product)
    return product

async def soft_delete_product(db: AsyncSession, product_id: int):
    product = await get_product(db, product_id)
    if not product:
        return None
    product.stock_quantity = 0
    await db.commit()
    return product

#warehouse
async def create_warehouse(db: AsyncSession, data: WarehouseCreate):
    warehouse = Warehouse(**data.model_dump())
    db.add(warehouse)
    await db.commit()
    await db.refresh(warehouse)
    return warehouse

async def get_warehouses(db: AsyncSession):
    result = await db.execute(select(Warehouse))
    return result.scalars().all()

async def get_warehouse(
    db: AsyncSession,
    warehouse_id: int
):
    result = await db.execute(select(Warehouse).where(Warehouse.warehouse_id == warehouse_id))
    return result.scalar_one_or_none()

async def update_pick_pack(
    db: AsyncSession,
    warehouse_id: int
):
    warehouse = await get_warehouse(db,warehouse_id)
    if not warehouse:
        return None
    warehouse.pick_and_pack = True
    result = await db.execute(select(Order).where(Order.product_id == warehouse.product_id,Order.order_status == OrderStatus.CONFIRMED))
    order = result.scalars().first()
    if order:
        order.order_status = OrderStatus.SHIPPED
        result = await db.execute(select(Tracking).where(Tracking.order_id == order.order_id))
        tracking = result.scalar_one_or_none()
        if tracking:
            tracking.current_status = OrderStatus.SHIPPED
            tracking.shipped_date = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(warehouse)
    return warehouse

#PAYMENT
async def process_payment_and_create_order(
    db: AsyncSession,
    data: PaymentCreate
):

    payment = None
    product_total_amount = 0
    cart_total_amount = 0

   
    if data.product_id:
        product = await get_product(db, data.product_id)

        if not product:
            raise HTTPException(status_code=404, detail="Product not found")

        product_total_amount = product.total_amount * data.product_quantity

        if product.stock_quantity < data.product_quantity:
            raise HTTPException(status_code=400, detail="Out of stock")

        payment = Payment(
            customer_id=data.customer_id,
            product_id=data.product_id,
            product_quantity=data.product_quantity,
            total_price=product_total_amount,
            payment_method=data.payment_method,
            payment_status=PaymentStatus.SUCCESS,
            transaction_id=str(uuid.uuid4())
        )

        db.add(payment)
        await db.commit()
        await db.refresh(payment)

        product.stock_quantity -= data.product_quantity
        await db.commit()

    elif data.cart_id:

        cart = await get_cart(db, data.cart_id)

        if not cart:
            raise HTTPException(status_code=404, detail="Cart not found")

        for item in cart.items:
            product = item.product

            if product.stock_quantity < item.quantity:
                raise Exception(f"{product.product_name} unavailable")

            cart_total_amount += product.total_amount * item.quantity

        payment = Payment(
            customer_id=data.customer_id,
            cart_id=data.cart_id,
            product_quantity=sum(item.quantity for item in cart.items),
            total_price=cart_total_amount,
            payment_method=data.payment_method,
            payment_status=PaymentStatus.PENDING,
            transaction_id=str(uuid.uuid4())
        )

        db.add(payment)
        await db.commit()
        await db.refresh(payment)

        for item in cart.items:
            product = item.product
            product.stock_quantity -= item.quantity

        await db.commit()

    order = Order(
        payment_id=payment.payment_id,
        customer_id=data.customer_id,
        total_price=payment.total_price,  
        order_status=OrderStatus.CONFIRMED
    )

    db.add(order)
    await db.commit()
    await db.refresh(order)


    tracking = Tracking(
        order_id=order.order_id,
        tracking_code="TRK-" + str(uuid.uuid4())[:8],
        current_status=OrderStatus.CONFIRMED
    )

    db.add(tracking)
    await db.commit()


    return {
        "message": "Success",
        "order_id": order.order_id,
        "payment_id": payment.payment_id,
        "order_status": "PLACED",
        "payment_status": payment.payment_status,
        
        # "product_total_amount": product_total_amount,
        # "cart_total_amount": cart_total_amount,
        # "final_total_amount": payment.total_price
    }


async def get_payments(db: AsyncSession):
    result = await db.execute(select(Payment))
    return result.scalars().all()


async def get_payment(db: AsyncSession, payment_id: int):
    result = await db.execute(select(Payment).where(Payment.payment_id == payment_id))
    return result.scalar_one_or_none()

async def update_payment(db: AsyncSession, payment_id: int, data: PaymentUpdate):
    payment = await get_payment(db, payment_id)
    if not payment:
        return None
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(payment, key, value)
    await db.commit()
    await db.refresh(payment)
    return payment

#order
async def create_order(db: AsyncSession, data: OrderCreate):
    order = Order(**data.model_dump())
    db.add(order)
    await db.commit()
    await db.refresh(order)
    return order

async def get_orders(db: AsyncSession):
    result = await db.execute(select(Order))
    return result.scalars().all()

async def get_order(db: AsyncSession, order_id: int):
    result = await db.execute(select(Order).where(Order.order_id == order_id))
    return result.scalar_one_or_none()

async def update_order(db: AsyncSession, order_id: int, data: OrderUpdate):
    order = await get_order(db, order_id)
    if not order:
        return None
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(order, key, value)
    await db.commit()
    await db.refresh(order)
    return order


async def soft_delete_order(db: AsyncSession, order_id: int):
    order = await get_order(db, order_id)
    if not order:
        return None
    order.order_status = OrderStatus.CANCELLED
    await db.commit()
    return order


# CART
async def create_cart(db: AsyncSession, data: CartCreate):
    cart = Cart(**data.model_dump())
    db.add(cart)
    await db.commit()
    await db.refresh(cart)
    return cart

async def get_carts(db: AsyncSession):
    result = await db.execute(select(Cart))
    return result.scalars().all()



async def get_cart(db: AsyncSession,cart_id: int):
    result = await db.execute(
        select(Cart).options(selectinload(Cart.items).selectinload(CartItem.product)).where(Cart.cart_id == cart_id))
    return result.scalar_one_or_none()

# CART ITEMS
async def create_cart_item(db: AsyncSession, data: CartItemsCreate):
    item = CartItem(**data.model_dump())
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return item


async def get_cart_items(db: AsyncSession):

    result = await db.execute(select(Cart).options(selectinload(Cart.items).selectinload(CartItem.product)))
    carts = result.scalars().all()

    response = []

    for cart in carts:

        total_amount = 0
        products = []
        
        for item in cart.items:
            subtotal = item.quantity * item.product.total_amount
            total_amount += subtotal
            products.append(
                {
                    "product_id": item.product_id,
                    "product_name": item.product.product_name,
                    "quantity": item.quantity,
                    "price": item.product.total_amount,
                    "subtotal": subtotal
                }
            )

        response.append(
            {
                "customer_id": cart.customer_id,
                "cart_id": cart.cart_id,
                "total_amount": total_amount,
                "products": products
            }
        )
    return response

#tracking
async def create_tracking(db: AsyncSession, data: TrackingCreate):
    ret = Tracking(**data.model_dump())
    db.add(ret)
    await db.commit()
    await db.refresh(ret)
    return ret

async def get_all_tracking(db: AsyncSession):
    result = await db.execute(select(Tracking))
    return result.scalars().all()


async def get_tracking(db: AsyncSession, order_id: int):
    result = await db.execute(select(Tracking).where(Tracking.order_id == order_id))
    return result.scalar_one_or_none()


async def update_tracking(db: AsyncSession, order_id: int, data: TrackingUpdate):
    tracking = await get_tracking(db, order_id)
    if not tracking:
        return None
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(tracking, key, value)
    await db.commit()
    await db.refresh(tracking)
    return tracking

#return
async def create_return(db: AsyncSession, data: ReturnCreate):
    ret = Return(**data.model_dump())
    db.add(ret)
    await db.commit()
    await db.refresh(ret)
    return ret

async def get_returns(db: AsyncSession):
    result = await db.execute(select(Return))
    return result.scalars().all()

async def get_return(db: AsyncSession, return_id: int):
    result = await db.execute(select(Return).where(Return.return_id == return_id))
    return result.scalar_one_or_none()

async def update_return(db: AsyncSession, return_id: int, data: ReturnUpdate):
    ret = await get_return(db, return_id)
    if not ret:
        return None
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(ret, key, value)
    await db.commit()
    await db.refresh(ret)
    return ret

#review
async def create_review(db: AsyncSession, data: ReviewCreate):
    review = Review(**data.model_dump())
    db.add(review)
    await db.commit()
    await db.refresh(review)
    return review

async def get_reviews(db: AsyncSession):
    result = await db.execute(select(Review).where(Review.is_active == True))
    return result.scalars().all()

async def update_review(db: AsyncSession, review_id: int, data: ReviewUpdate):
    result = await db.execute(select(Review).where(
    Review.review_id == review_id,
    Review.is_active == True
))
    review = result.scalar_one_or_none()
    if not review:
        return None
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(review, key, value)
    await db.commit()
    await db.refresh(review)
    return review


async def delete_review(db: AsyncSession, review_id: int):
    result = await db.execute(select(Review).where(Review.review_id == review_id))
    review = result.scalar_one_or_none()
    if not review:
        return None
    review.is_active = False
    await db.commit()
    await db.refresh(review)
    return review