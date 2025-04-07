from fastapi import FastAPI,Depends,HTTPException,status
from sqlalchemy import delete
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from fastapi.routing import APIRouter
from typing import List
from ..database.database import get_DB
from ..database.model import ProductDiscount,Product
from ..database.schema import DiscountCreate,DiscountBase,ProductDiscountCreateSchema,ProductDiscountUpdateSchema, ProductDiscountBaseSchema,Login,TokenData
from ..authentication.authentication import get_current_user

router = APIRouter(
    prefix='/productdiscounts',
    tags=['Product Discount']
)

@router.post('',response_model=ProductDiscountBaseSchema)
async def create_product_discount(request : ProductDiscountCreateSchema,db : AsyncSession = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    add_product_discount = ProductDiscount(
        product_id = request.product_id,
        discount_type = request.discount_type,
        discount_value = request.discount_value,
        start_date = request.start_date,
        end_date = request.end_date,
        description = request.description
    )
    db.add(add_product_discount)
    await db.commit()
    await db.refresh(add_product_discount)

    if add_product_discount:
        calculate_amount_product = await db.execute(select(Product).where(Product.product_id == add_product_discount.product_id))
        for_calculation_data = calculate_amount_product.scalars().first()
        
        if add_product_discount.discount_type == 'Percentage':
            calculated_amount = for_calculation_data.price - ((for_calculation_data.price * add_product_discount.discount_value)/100)

            for_calculation_data.price = calculated_amount
            await db.commit()

        if add_product_discount.discount_type == 'Fixed':
            calculated_amount = for_calculation_data.price - add_product_discount.discount_value

            for_calculation_data.price = calculated_amount
            await db.commit()
    return add_product_discount

@router.put('/{id}',response_model=ProductDiscountBaseSchema)
async def update_product_discount(id : int,request : ProductDiscountUpdateSchema,db : AsyncSession = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    find_one = await db.execute(select(ProductDiscount).where(ProductDiscount.discount_id == id))
    run_find_one = find_one.scalars().first()

    if run_find_one.discount_type == 'Percentage':
        before_discount_value = run_find_one.discount_value
        before_discount_type = request.discount_type

    if run_find_one.discount_type == 'Fixed':
        before_discount_value = run_find_one.discount_value
        before_discount_type = request.discount_type

    if not run_find_one:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='Discount Not Found')
    
    run_find_one.product_id = request.product_id
    run_find_one.discount_type =  request.discount_type
    run_find_one.discount_value = request.discount_value
    run_find_one.start_date = request.start_date
    run_find_one.end_date = request.end_date
    run_find_one.description = request.description

    await db.commit()
    await db.refresh(run_find_one)

    if run_find_one.discount_value != request.discount_value:
        calculate_amount_product = await db.execute(select(Product).where(Product.product_id == run_find_one.product_id))
        for_calculation_data = calculate_amount_product.scalars().first()
        
        if before_discount_type != run_find_one.discount_type:
            if run_find_one.discount_type == 'Percentage':
                product_price_without_discount = for_calculation_data.price + before_discount_value
                calculated_amount = product_price_without_discount - ((product_price_without_discount * run_find_one.discount_value)/100)
                for_calculation_data.price = calculated_amount
                await db.commit()
            if run_find_one.discount_type == 'Fixed':
                product_price_without_discount = for_calculation_data.price + ((for_calculation_data.price * before_discount_value)/100)

                calculated_amount = product_price_without_discount - run_find_one.discount_value
                for_calculation_data.price = calculated_amount
                await db.commit()

        if before_discount_type == run_find_one.discount_type:
        
            if run_find_one.discount_type == 'Percentage':
                if run_find_one.discount_value != before_discount_value:
                    if before_discount_value > run_find_one.discount_value:
                        diffrence_in_percent = before_discount_value - run_find_one.discount_value
                        calculated_amount = for_calculation_data.price + ((for_calculation_data.price * diffrence_in_percent)/100)
                        for_calculation_data.price = calculated_amount
                        await db.commit()
                    if before_discount_value < run_find_one.discount_value:
                        diffrence_in_percent = run_find_one.discount_value - before_discount_value
                        calculated_amount = for_calculation_data.price - ((for_calculation_data.price * diffrence_in_percent)/100)
                        for_calculation_data.price = calculated_amount
                        await db.commit()

                    

            if run_find_one.discount_type == 'Fixed':
                if run_find_one.discount_value != before_discount_value:
                    if before_discount_value > run_find_one.discount_value:
                        diffrence_in_simple_value = before_discount_value - run_find_one.discount_value
                        calculated_amount = for_calculation_data.price + diffrence_in_simple_value
                        for_calculation_data.price = calculated_amount
                        await db.commit()
                    if before_discount_value < run_find_one.discount_value:
                        diffrence_in_percent = run_find_one.discount_value - before_discount_value
                        calculated_amount = for_calculation_data.price - diffrence_in_percent
                        for_calculation_data.price = calculated_amount
                        await db.commit()

    
    return run_find_one

# @router.get('',response_model=List[ProductDiscountBaseSchema])
# async def get_all_product(db : AsyncSession = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
#     find_all_query = db.execute
#     pass
