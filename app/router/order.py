from fastapi import Depends,status,HTTPException
from fastapi.routing import APIRouter
from ..database.schema import OrderCreateSchema,Login,OrderResponseSchema,OrderItemResponseSchema,OrderItemUpdateSchema,OrderUpdateSchema,TokenData,PaymentResponseSchema
from ..database.model import Order,OrderItem,Discount,User,UserAddress,Payment,Product
from sqlalchemy.future import select
from sqlalchemy import delete,and_
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from ..database.database import get_DB
from typing import List
from ..authentication.authentication import get_current_user
import json
router = APIRouter(
    prefix="/order",
    tags=['order']
)

@router.post('',response_model=OrderResponseSchema)
async def create_order(request : OrderCreateSchema,db : AsyncSession = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):

    default_address_query = await db.execute(
        select(UserAddress).where(
            and_(
                UserAddress.user_id == current_user.user.user_id,
                UserAddress.is_default == True
            )
        )
    )
    default_address = default_address_query.scalars().first()
    
    serialized_address = json.dumps({
        "address": default_address.address,
        "city": default_address.city,
        "state": default_address.state,
        "country": default_address.country,
        "zip_code": default_address.zip_code
    })
    print("🚀 ~ serialized_address:", serialized_address)

    set_order_data = Order(
        user_id = current_user.user.user_id,
        shipping_address = serialized_address,
        total_amount = request.total_amount,
        status = request.status,
        payment_status = request.payment_status
    )
    db.add(set_order_data)
    await db.commit()
    await db.refresh(set_order_data)
    print("justtttttttttttttttttt", request.discount)
    # discount wala part
    if(request.discount):
        discount_data_to_add = Discount(
            order_id = set_order_data.order_id,
            discount_amount = request.discount[0].discount_amount,
            coupon_id = request.discount[0].coupon_id
        )
        db.add(discount_data_to_add)
        await db.commit()
        await db.refresh(discount_data_to_add)

    if request.order_items:
          for item in request.order_items:
            set_order_item = OrderItem(
                order_id=set_order_data.order_id,  
                product_id=item.product_id,
                quantity=item.quantity,
                price=item.price,
                total_price=item.total_price                
            )
            db.add(set_order_item)
            await db.commit()
    await db.refresh(set_order_data)

    

    order_items_result = await db.execute(select(OrderItem).where(OrderItem.order_id == set_order_data.order_id))
    order_items = order_items_result.scalars().all()
    

    added_data = Payment(
        order_id = set_order_data.order_id,
        user_id = current_user.user.user_id,
        amount = request.total_amount,
        payment_method = request.payment_method,
        payment_status = request.payment_status
    )
    print("🚀 ~ request.payment_method:", request.payment_method)
    db.add(added_data)
    await db.commit()
    await db.refresh(added_data)

    payments_result = await db.execute(select(Payment).where(Payment.order_id == set_order_data.order_id)) 
    payments = payments_result.scalars().all()
    for item in payments:
        print("🚀 ~ item:", item.payment_method)
        
    set_order_data.payment_status = 'paid'
    await db.commit()
     
    response_data = OrderResponseSchema(
        order_id=set_order_data.order_id,
        user_id=set_order_data.user_id,
        shipping_address=set_order_data.shipping_address,
        total_amount=set_order_data.total_amount,
        status=set_order_data.status,
        payment_status=set_order_data.payment_status,
        order_date=set_order_data.order_date,
        created_at=set_order_data.created_at,
        order_items=[OrderItemResponseSchema(
            order_item_id=item.order_item_id,
            order_id=item.order_id,
            product_id=item.product_id,
            quantity=item.quantity,
            price=item.price,
            total_price=item.total_price
        ) for item in order_items],
        payments=[PaymentResponseSchema(
            payment_id=payment.payment_id,
            order_id=payment.order_id,
            user_id=payment.user_id,
            amount=payment.amount,
            payment_date=payment.payment_date,
            payment_status=payment.payment_status
        ) for payment in payments]
    )

    return response_data


@router.put('/{id}')
async def update_order(
    id: int,
    request: OrderUpdateSchema,
    db: AsyncSession = Depends(get_DB),
    current_user: TokenData = Depends(get_current_user)
):
    # Fetch order with relationships pre-loaded
    query = select(Order).options(selectinload(Order.order_items)).where(Order.order_id == id)
    result = await db.execute(query)
    found_one = result.scalar_one_or_none()

    if not found_one:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='This order is not registered with us'
        )

    if request.shipping_address is not None:
        found_one.shipping_address = request.shipping_address
    if request.total_amount is not None:
        found_one.total_amount = request.total_amount
    if request.status is not None:
        found_one.status = request.status
    if request.payment_status is not None:
        found_one.payment_status = request.payment_status

    query = (
            select(Order)
            .options(selectinload(Order.order_items))
            .where(Order.order_id == id)
        )
    
    result = await db.execute(query)
    already_existing_order= result.unique().scalar_one_or_none()

    if request.order_items:
        existing_attributes = {attr.order_item_id: attr for attr in already_existing_order.order_items}
        sent_attributes = {attr.order_item_id: attr for attr in request.order_items if attr.order_item_id is not None}
    
    for attr_id, sent_attr in sent_attributes.items():
        if attr_id in existing_attributes:
            existing_attr = existing_attributes[attr_id]
            existing_attr.product_id = sent_attr.product_id
            existing_attr.quantity = sent_attr.quantity
            existing_attr.price = sent_attr.price
            existing_attr.total_price = sent_attr.total_price
    
    new_attributes = [attr for attr in request.order_items if attr.order_item_id is None]
    for new_attr in new_attributes:
        attribute = OrderItem(
            product_id=id,
            quantity=new_attr.quantity,
            price=new_attr.price,
            total_price=new_attr.total_price,
        )
        db.add(attribute)

    ids_to_delete_attr = list(set(existing_attributes.keys()) - set(sent_attributes.keys()))
    if ids_to_delete_attr:
        delete_stmt = delete(OrderItem).where(
            OrderItem.order_item_id.in_(ids_to_delete_attr)
        )
        await db.execute(delete_stmt)


    await db.commit()
    await db.refresh(found_one)


    return {"detail": "updated successfully"}
        
    

@router.get('/{order_id}')
async def get_order_by_id(
    order_id: int,
    db: AsyncSession = Depends(get_DB),
    current_user: TokenData = Depends(get_current_user)
):
    # Fetch the order with related order items and product details
    execute_get_all_data = await db.execute(
        select(Order)
        .options(
            selectinload(Order.order_items).selectinload(OrderItem.product).selectinload(Product.images)
        )
        .where(
            and_(
                Order.user_id == current_user.user.user_id,
                Order.order_id == order_id
            )
        )
    )
    get_all_data = execute_get_all_data.scalars().first()

    if not get_all_data:
        raise HTTPException(status_code=404, detail="Order not found")

    # Fetch payments for the order
    payments_result = await db.execute(
        select(Payment).where(Payment.order_id == get_all_data.order_id)
    )
    payments = payments_result.scalars().all()

    return {
        "order_id": get_all_data.order_id,
        "shipping_address": get_all_data.shipping_address,
        "total_amount": get_all_data.total_amount,
        "status": get_all_data.status,
        "payment_status": get_all_data.payment_status,
        "order_date": get_all_data.order_date,
        "created_at": get_all_data.created_at,
        "order_items": [
            {
                "order_item_id": item.order_item_id,
                "order_id": item.order_id,
                "product_id": item.product_id,
                "quantity": item.quantity,
                "price": item.price,
                "total_price": item.total_price,
                "product": {
                    "product_id": item.product.product_id,
                    "product_name": item.product.product_name,
                    "product_description": item.product.description,
                    "product_price": item.product.price,
                    "product_images": [
                        {
                            "image_id": image.product_image_id,
                            "image_url": image.image_url
                        } for image in item.product.images or []
                    ]
                } if item.product else None
            } for item in get_all_data.order_items or []
        ],
        "payments": [
            {
                "payment_id": payment.payment_id,
                "order_id": payment.order_id,
                "user_id": payment.user_id,
                "amount": payment.amount,
                "payment_date": payment.payment_date,
                "payment_status": payment.payment_status
            } for payment in payments
        ]
    }


@router.get('')
async def get_all_order(
    db: AsyncSession = Depends(get_DB),
    current_user: TokenData = Depends(get_current_user)
):
    # Fetch the user
    execute_get_user_id = await db.execute(
        select(User).where(User.email == current_user.email)
    )
    get_user_id = execute_get_user_id.scalars().first()

    if not get_user_id:
        raise HTTPException(status_code=404, detail="User not found")

    # Fetch orders with related order_items and products
    execute_get_all_data = await db.execute(
        select(Order)
        .options(
            selectinload(Order.order_items).selectinload(OrderItem.product)
        )
        .where(Order.user_id == get_user_id.user_id)
    )
    get_all_data = execute_get_all_data.scalars().all()

    # Fetch payments for the orders
    payments_result = await db.execute(
        select(Payment).where(Payment.order_id.in_([order.order_id for order in get_all_data]))
    )
    payments = payments_result.scalars().all()
    payments_dict = {payment.order_id: payment for payment in payments}

    # Build response
    return [
        {
            "order_id": order.order_id,
            "shipping_address": order.shipping_address,
            "total_amount": order.total_amount,
            "status": order.status,
            "payment_status": order.payment_status,
            "order_date": order.order_date,
            "created_at": order.created_at,
            "order_items": [
                {
                    "order_item_id": item.order_item_id,
                    "order_id": item.order_id,
                    "product_id": item.product_id,
                    "quantity": item.quantity,
                    "price": item.price,
                    "total_price": item.total_price,
                    "product": {
                        "product_id": item.product.product_id,
                        "product_name": item.product.product_name,
                        "product_description": item.product.description,
                        "product_price": item.product.price
                    } if item.product else None
                } for item in order.order_items or []
            ],
            "payments": [
                {
                    "payment_id": payment.payment_id,
                    "order_id": payment.order_id,
                    "user_id": payment.user_id,
                    "amount": payment.amount,
                    "payment_date": payment.payment_date,
                    "payment_status": payment.payment_status
                } for payment in payments if payment.order_id == order.order_id
            ]
        } for order in get_all_data
    ]



@router.delete('/{id}')
async def delete_all_product(id: int,db : AsyncSession = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    # delete_stmt = delete(ProductImage).where(
    #         ProductImage.product_image_id.in_(ids_to_delete)
    #     )
    #     await db.execute(delete_stmt)
    #     await db.commit()

    
    delete_product_image = delete(OrderItem).where(
        OrderItem.order_id == id
    )
    await db.execute(delete_product_image)
    await db.commit()

    delete_product = delete(Order).where(
        Order.order_id == id
    )

    await db.execute(delete_product)
    await db.commit()

    return {"detail" : "Order has been deleted successfully"}