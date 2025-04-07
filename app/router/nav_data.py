from fastapi import APIRouter,HTTPException,status,Depends
from ..database.database import get_DB
from ..authentication.authentication import get_current_user
from sqlalchemy.ext.asyncio import AsyncSession
from ..database.model import Product,Category,ProductAttribute,ProductDiscount,ProductImage,Brand
from ..database.schema import Login,TokenData
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
router = APIRouter(
    prefix='/nav',
    tags=['/nav']
)

@router.get('/categorywise/')
async def nav_category(category_id : int,db : AsyncSession = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    print("🚀 ~ category_id:::::::::::::::::::::::::::::::::::::::::::::", category_id)
    query_for_getting_data = await db.execute(select(Product)
                                              .options(selectinload(Product.attributes),selectinload(Product.productdiscounts),selectinload(Product.images),selectinload(Product.brand),selectinload(Product.category))
                                              .where(Product.category_id == category_id))
    data_got_from_query = query_for_getting_data.scalars().all()
    print("🚀 ~ data_got_from_query:", data_got_from_query)

    return [
        {
            "product_id": product.product_id,
            "category_id": product.category_id,
            "brand_id" : product.brand_id,
            "product_name": product.product_name,
            "description": product.description,
            "price": float(product.price),  
            "stock": product.stock,
            "status": product.status,
            "created_at": product.created_at,
            "updated_at": product.updated_at,
            "images": [
                {
                    "image_id": img.product_image_id,
                    "product_id": img.product_id,
                    "image_url": img.image_url,
                    "alt_text": img.alt_text,
                    "created_at": img.created_at
                } for img in (product.images or [])
            ],
             "attributes" : [
                {
                    "attribute_id": attr.attribute_id,
                    "product_id": attr.product_id,
                    "attribute_name": attr.attribute_name,
                    "attribute_value": attr.attribute_value
                } for attr in product.attributes or []
            ],
             "productdiscounts" : [
                {
                    "product_id": disc.product_id,
                    "discount_type": disc.discount_type,
                    "discount_value": disc.discount_value,
                    "start_date": disc.start_date,
                    "end_date" : disc.end_date,
                    "description" : disc.description
                } for disc in product.productdiscounts or []
            ],
            "productbrand" : [
                {
                    "brandName": product.brand.brandName,
                    "brandId" : product.brand.brandId
                } 
            ]
        } for product in data_got_from_query
    ]
    pass