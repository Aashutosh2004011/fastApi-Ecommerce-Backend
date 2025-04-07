import datetime
from fastapi import FastAPI,HTTPException,status,Depends
from sqlalchemy.orm import selectinload,joinedload
from sqlalchemy.future import select
from sqlalchemy import delete
from fastapi.routing import APIRouter
from typing import List,Optional
from ..database.database import get_DB
from sqlalchemy import func
import json
from ..database.model import Product, ProductImage,ProductAttribute,Category,Order,OrderItem,UserView,User,Cart,CartItem
from ..database.schema import CartBase,CartCreate,CartItemBase,CartItemCreate,CartItemResponse,CartResponse,Login,TokenData,QuantityUpdate
from ..authentication.authentication import get_current_user
from sqlalchemy.ext.asyncio import AsyncSession
import logging
from datetime import datetime
import sys
import traceback

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


router = APIRouter(
    prefix='/cart',
    tags=['Cart']
)


@router.post('')
async def add_cart(request: CartItemCreate, db: AsyncSession = Depends(get_DB), current_user: TokenData = Depends(get_current_user)):

    query_for_user = await db.execute(select(User).where(User.email == current_user.email))
    got_data = query_for_user.scalars().first()

    if not got_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='You are not registered')

    query_checking_cart = await db.execute(select(Cart).where(Cart.user_id == got_data.user_id))
    cart_available = query_checking_cart.scalars().first()

    if cart_available:
        resulten = await db.execute(select(CartItem).where(CartItem.product_id == request.product_id))
        already_product_is_in_cart = resulten.scalar_one_or_none()
        if already_product_is_in_cart:
            already_product_is_in_cart.quantity += 1
            await db.commit()
            await db.refresh(already_product_is_in_cart)
        else:
            add_cart_item = CartItem(
                cart_id=cart_available.cart_id,
                product_id=request.product_id,
                quantity=request.quantity
            )
            db.add(add_cart_item)
            await db.commit()
            await db.refresh(add_cart_item)
    
    else:
        create_cart = Cart(user_id=got_data.user_id)
        db.add(create_cart)
        await db.commit()
        await db.refresh(create_cart)

        add_cart_item = CartItem(
            cart_id=create_cart.cart_id,
            product_id=request.product_id,
            quantity=request.quantity
        )
        db.add(add_cart_item)
        await db.commit()
        await db.refresh(create_cart)

    get_created_data = (
        select(Cart)
        .options(selectinload(Cart.cart_items))
        .where(Cart.cart_id == (cart_available.cart_id if cart_available else create_cart.cart_id))
    )
    execute_query = await db.execute(get_created_data)
    got_created_data = execute_query.scalars().first()

    return {
        "user_id": got_created_data.user_id,
        "cart_id": got_created_data.cart_id,
        "cart_items": [
            {
                "product_id": item.product_id,
                "quantity": item.quantity,
                "cart_item_id": item.cart_item_id
            }
            for item in got_created_data.cart_items
        ]
    }

@router.delete('/{id}')
async def remove_from_cart(id: int,db: AsyncSession = Depends(get_DB), current_user: TokenData = Depends(get_current_user)):
    delete_query = delete(CartItem).where(CartItem.cart_item_id == id)
    execute_delete_query = await db.execute(delete_query)

    await db.commit()
    return {"detail" : "deleted successfully"}

@router.get("")
async def get_user_cart(
    db: AsyncSession = Depends(get_DB),
    current_user: TokenData = Depends(get_current_user)
):
    try:
        # Enhanced query with all needed relationships
        query = (
            select(Cart)
            .options(
                joinedload(Cart.cart_items)
                .joinedload(CartItem.product)
                .joinedload(Product.images),
                joinedload(Cart.cart_items)
                .joinedload(CartItem.product)
                .joinedload(Product.brand),
                joinedload(Cart.cart_items)
                .joinedload(CartItem.product)
                .joinedload(Product.category),
                joinedload(Cart.cart_items)
                .joinedload(CartItem.product)
                .joinedload(Product.attributes),
                joinedload(Cart.cart_items)
                .joinedload(CartItem.product)
                .joinedload(Product.productdiscounts)
            )
            .where(Cart.user_id == current_user.user.user_id)
        )

        result = await db.execute(query)
        cart = result.scalars().first()
        
        if not cart:
            return []

        response = []
        for item in cart.cart_items:
            product = item.product
            
            # Get active discounts
            current_time = datetime.utcnow()
            active_discounts = []
            if product.productdiscounts:
                active_discounts = [
                    {
                        "discount_id": d.discount_id,
                        "discount_type": d.discount_type,
                        "discount_value": d.discount_value,
                        "start_date": d.start_date,
                        "end_date": d.end_date,
                        "description": d.description
                    }
                    for d in product.productdiscounts
                    if (d.start_date <= current_time and 
                        (d.end_date is None or d.end_date >= current_time))
                ]

            # Calculate final price with discounts
            final_price = product.price
            for discount in active_discounts:
                if discount["discount_type"].lower() == "percentage":
                    final_price -= (product.price * discount["discount_value"] / 100)
                elif discount["discount_type"].lower() == "fixed":
                    final_price -= discount["discount_value"]
            final_price = max(final_price, 0)

            response.append({
                "cart_item_id": item.cart_item_id,
                "quantity": item.quantity,
                "subtotal": round(final_price * item.quantity, 2),
                "product": {
                    "product_id": product.product_id,
                    "name": product.product_name,
                    "description": product.description,
                    "base_price": product.price,
                    "final_price": round(final_price, 2),
                    "stock": product.stock,
                    "status": product.status,
                    "images": [
                        {
                            "image_id": img.product_image_id,
                            "url": img.image_url,
                            "alt_text": img.alt_text
                        }
                        for img in product.images
                    ] if product.images else [],
                    "attributes": [
                        {
                            "id": attr.attribute_id,
                            "name": attr.attribute_name,
                            "value": attr.attribute_value
                        }
                        for attr in product.attributes
                    ] if product.attributes else [],
                    "active_discounts": active_discounts,
                    "brand": {
                        "brand_id": product.brand.brandId,
                        "name": product.brand.brandName
                    } if product.brand else None,
                    "category": {
                        "category_id": product.category.category_id,
                        "name": product.category.category_name,
                        "description": product.category.description,
                        "parent_id": product.category.parent_id
                    } if product.category else None
                }
            })

        return {
            "cart_id": cart.cart_id,
            "created_at": cart.created_at,
            "updated_at": cart.updated_at,
            "items": response,
            "total_items": len(response),
            "cart_total": round(sum(item["subtotal"] for item in response), 2)
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
    


def calculate_final_price(quantity: int, base_price: float, discounts: List[dict]) -> float:
    """Calculate final price after applying all applicable discounts"""
    final_price = quantity * base_price
    
    for discount in discounts:
        if discount["discount_type"] == "PERCENTAGE":
            final_price -= (final_price * discount["discount_value"] / 100)
        elif discount["discount_type"] == "FIXED":
            final_price -= discount["discount_value"]
    
    return max(final_price, 0)

@router.get('/length/cart')
async def get_all_cart_items(
    db: AsyncSession = Depends(get_DB),      
    current_user: TokenData = Depends(get_current_user)
):
    
    if not current_user.user:   
        return {"message": "User not found"}
    
    cart_item_count_query = (
        select(func.count(CartItem.cart_item_id)) 
        .join(Cart, Cart.cart_id == CartItem.cart_id)
        .where(Cart.user_id == current_user.user.user_id) 
    )
    
    result = await db.execute(cart_item_count_query)
    total_cart_items = result.scalar()

    return {"total_items": total_cart_items}

@router.patch('/item/{cart_item_id}')
async def get_all_cart_items(
    cart_item_id : int,
    request : QuantityUpdate,
    db: AsyncSession = Depends(get_DB), 
    current_user: TokenData = Depends(get_current_user),
):
    query_to_add_qty = await db.execute(select(CartItem).where(CartItem.cart_item_id == cart_item_id))
    the_data_we_got = query_to_add_qty.scalars().first()

    the_data_we_got.quantity = request.quantity

    await db.commit()
    await db.refresh(the_data_we_got)
    
    

    return the_data_we_got.quantity