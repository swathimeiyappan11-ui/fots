from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import crud
import schemas
from database import get_db, engine, Base

app = FastAPI(title="Order Tracking System")


@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


# CUSTOMER
@app.post("/customers", response_model=schemas.CustomerResponse, tags=["Customer"])
async def create_customer(data: schemas.CustomerCreate, db: AsyncSession = Depends(get_db)):
    return await crud.create_customer(db, data)


@app.get("/customers", response_model=List[schemas.CustomerResponse], tags=["Customer"])
async def get_customers(db: AsyncSession = Depends(get_db)):
    return await crud.get_customers(db)


@app.get("/customers/{customer_id}", response_model=schemas.CustomerResponse, tags=["Customer"])
async def get_customer(customer_id: int, db: AsyncSession = Depends(get_db)):
    customer = await crud.get_customer(db, customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


@app.put("/customers/{customer_id}", response_model=schemas.CustomerResponse, tags=["Customer"])
async def update_customer(customer_id: int, data: schemas.CustomerUpdate, db: AsyncSession = Depends(get_db)):
    customer = await crud.update_customer(db, customer_id, data)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


@app.delete("/customers/{customer_id}", tags=["Customer"])
async def delete_customer(customer_id: int, db: AsyncSession = Depends(get_db)):
    customer = await crud.soft_delete_customer(db, customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return {"message": "Customer deactivated (soft deleted)"}


#PRODUCT 
@app.post("/products", response_model=schemas.ProductResponse, tags=["Products"])
async def create_product(data: schemas.ProductCreate, db: AsyncSession = Depends(get_db)):
    return await crud.create_product(db, data)


@app.get("/products", response_model=List[schemas.ProductResponse],tags=["Products"])
async def get_products(db: AsyncSession = Depends(get_db)):
    return await crud.get_products(db)


@app.get("/products/{product_id}", response_model=schemas.ProductResponse,tags=["Products"])
async def get_product(product_id: int, db: AsyncSession = Depends(get_db)):
    product = await crud.get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.put("/products/{product_id}", response_model=schemas.ProductResponse,tags=["Products"])
async def update_product(product_id: int, data: schemas.ProductUpdate, db: AsyncSession = Depends(get_db)):
    product = await crud.update_product(db, product_id, data)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.delete("/products/{product_id}",tags=["Products"])
async def delete_product(product_id: int, db: AsyncSession = Depends(get_db)):
    product = await crud.soft_delete_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Product deleted or Out of Stock"}

#Warehouse
@app.post("/warehouses",response_model=schemas.WarehouseResponse,tags=["Warehouse"])
async def create_warehouse(
    data: schemas.WarehouseCreate,
    db: AsyncSession = Depends(get_db)
):
    return await crud.create_warehouse(db,data)

@app.get("/warehouses",response_model=List[schemas.WarehouseResponse],tags=["Warehouse"])
async def get_warehouses(
    db: AsyncSession = Depends(get_db)
):
    return await crud.get_warehouses(db)

@app.get("/warehouses/{warehouse_id}", response_model=schemas.WarehouseResponse,tags=["Warehouse"])
async def get_warehouse(
    warehouse_id: int,
    db: AsyncSession = Depends(get_db)
):
    warehouse = await crud.get_warehouse(db,warehouse_id)
    if not warehouse:
        raise HTTPException(status_code=404,detail="Warehouse not found")
    return warehouse

@app.put("/warehouses/{warehouse_id}/pick-pack",response_model=schemas.WarehouseResponse,tags=["Warehouse"])
async def pick_pack(
    warehouse_id: int,
    db: AsyncSession = Depends(get_db)
):
    warehouse = await crud.update_pick_pack(db,warehouse_id)
    if not warehouse:
        raise HTTPException(status_code=404,detail="Warehouse not found")
    return warehouse

# PAYMENT -> ORDER -> TRACKING 
@app.post("/payments", response_model=schemas.OrderPlacedResponse,tags=["Payments"])
async def create_payment(data: schemas.PaymentCreate, db: AsyncSession = Depends(get_db)):
    result = await crud.process_payment_and_create_order(db, data)
    return result


@app.get("/payments", response_model=List[schemas.PaymentResponse],tags=["Payments"])
async def get_payments(db: AsyncSession = Depends(get_db)):
    return await crud.get_payments(db)


@app.get("/payments/{payment_id}", response_model=schemas.PaymentResponse,tags=["Payments"])
async def get_payment(payment_id: int, db: AsyncSession = Depends(get_db)):
    payment = await crud.get_payment(db, payment_id)
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    return payment


@app.put("/payments/{payment_id}", response_model=schemas.PaymentResponse,tags=["Payments"])
async def update_payment(payment_id: int, data: schemas.PaymentUpdate, db: AsyncSession = Depends(get_db)):
    payment = await crud.update_payment(db, payment_id, data)
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    return payment


# ORDER 
@app.post("/orders", response_model=schemas.OrderResponse,tags=["Orders"])
async def create_order(data: schemas.OrderCreate, db: AsyncSession = Depends(get_db)):
    return await crud.create_order(db, data)


@app.get("/orders", response_model=List[schemas.OrderResponse],tags=["Orders"])
async def get_orders(db: AsyncSession = Depends(get_db)):
    return await crud.get_orders(db)


@app.get("/orders/{order_id}", response_model=schemas.OrderResponse,tags=["Orders"])
async def get_order(order_id: int, db: AsyncSession = Depends(get_db)):
    order = await crud.get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@app.put("/orders/{order_id}", response_model=schemas.OrderResponse,tags=["Orders"])
async def update_order(order_id: int, data: schemas.OrderUpdate, db: AsyncSession = Depends(get_db)):
    order = await crud.update_order(db, order_id, data)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@app.delete("/orders/{order_id}",tags=["Orders"])
async def cancel_order(order_id: int, db: AsyncSession = Depends(get_db)):
    order = await crud.soft_delete_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return {"message": "Order cancelled (soft deleted)"}

##cart
@app.post("/cart", response_model=schemas.CartResponse,tags=["Cart"])
async def create_cart(data: schemas.CartCreate, db: AsyncSession = Depends(get_db)):
    return await crud.create_cart(db, data)


@app.get("/cart", response_model=List[schemas.CartResponse],tags=["Cart"])
async def get_carts(db: AsyncSession = Depends(get_db)):
    return await crud.get_carts(db)


@app.get("/cart/{cart_id}", response_model=schemas.CartResponse,tags=["Cart"])
async def get_cart(cart_id: int, db: AsyncSession = Depends(get_db)):
    ret = await crud.get_cart(db, cart_id)
    if not ret:
        raise HTTPException(status_code=404, detail="Cart not found")
    return ret

##cart-items
@app.post("/cart_items", response_model=schemas.CartItemsResponse,tags=["Cart-Items"])
async def create_cart_item(data: schemas.CartItemsCreate, db: AsyncSession = Depends(get_db)):
    return await crud.create_cart_item(db, data)


@app.get("/cart_items",tags=["Cart-Items"])
async def cart_items(
    db: AsyncSession = Depends(get_db)
):
    return await crud.get_cart_items(db)

# Tracking
@app.post("/tracking", response_model=schemas.TrackingResponse,tags=["Tracking"])
async def create_tracking(data: schemas.TrackingCreate, db: AsyncSession = Depends(get_db)):
    return await crud.create_tracking(db, data)


@app.get("/tracking", response_model=List[schemas.TrackingResponse],tags=["Tracking"])
async def get_all_tracking(db: AsyncSession = Depends(get_db)):
    return await crud.get_all_tracking(db)


@app.get("/tracking/{order_id}", response_model=schemas.TrackingResponse,tags=["Tracking"])
async def get_tracking(order_id: int, db: AsyncSession = Depends(get_db)):
    tracking = await crud.get_tracking(db, order_id)
    if not tracking:
        raise HTTPException(status_code=404, detail="Tracking not found")
    return tracking


@app.put("/tracking/{order_id}", response_model=schemas.TrackingResponse,tags=["Tracking"])
async def update_tracking(order_id: int, data: schemas.TrackingUpdate, db: AsyncSession = Depends(get_db)):
    tracking = await crud.update_tracking(db, order_id, data)
    if not tracking:
        raise HTTPException(status_code=404, detail="Tracking not found")
    return tracking


# RETURN
@app.post("/returns", response_model=schemas.ReturnResponse,tags=["Return"])
async def create_return(data: schemas.ReturnCreate, db: AsyncSession = Depends(get_db)):
    return await crud.create_return(db, data)


@app.get("/returns", response_model=List[schemas.ReturnResponse],tags=["Return"])
async def get_returns(db: AsyncSession = Depends(get_db)):
    return await crud.get_returns(db)


@app.get("/returns/{return_id}", response_model=schemas.ReturnResponse,tags=["Return"])
async def get_return(return_id: int, db: AsyncSession = Depends(get_db)):
    ret = await crud.get_return(db, return_id)
    if not ret:
        raise HTTPException(status_code=404, detail="Return not found")
    return ret


@app.put("/returns/{return_id}", response_model=schemas.ReturnResponse,tags=["Return"])
async def update_return(return_id: int, data: schemas.ReturnUpdate, db: AsyncSession = Depends(get_db)):
    ret = await crud.update_return(db, return_id, data)
    if not ret:
        raise HTTPException(status_code=404, detail="Return not found")
    return ret


# review
@app.post("/reviews", response_model=schemas.ReviewResponse,tags=["Review"])
async def create_review(data: schemas.ReviewCreate, db: AsyncSession = Depends(get_db)):
    return await crud.create_review(db, data)


@app.get("/reviews", response_model=List[schemas.ReviewResponse],tags=["Review"])
async def get_reviews(db: AsyncSession = Depends(get_db)):
    return await crud.get_reviews(db)


@app.put("/reviews/{review_id}", response_model=schemas.ReviewResponse,tags=["Review"])
async def update_review(review_id: int, data: schemas.ReviewUpdate, db: AsyncSession = Depends(get_db)):
    review = await crud.update_review(db, review_id, data)
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    return review


@app.delete("/reviews/{review_id}",tags=["Review"])
async def delete_review(review_id: int, db: AsyncSession = Depends(get_db)):
    review = await crud.delete_review(db, review_id)
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    return {"message": "Review deleted"}