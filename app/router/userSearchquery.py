from typing import Optional
from fastapi import Depends,HTTPException,status,APIRouter,Request
import requests
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy.sql import or_
from ..database.model import UserSearchQuery,Product,Brand,ProductAttribute,Brand,User,Category
from ..database.database import get_DB
from ..database.schema import UserSearchQueryCreate,Login,TokenData
from ..authentication.authentication import get_current_user
from user_agents import parse
from sqlalchemy import case, desc
import time
import json

router = APIRouter(
    prefix='/searchQuery',
    tags=['searchQuery']
)

@router.post('')
async def searchQuery(
    request: Request,
    search_data: UserSearchQueryCreate,
    db: AsyncSession = Depends(get_DB),
    current_user: TokenData = Depends(get_current_user), 
):
    # Fetch the user from the database using the email from current_user
    result = await db.execute(select(User).where(User.email == current_user.email))
    user = result.scalars().first()

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    user_id = user.user_id  
    start_time = time.perf_counter()

    # Getting user-agent and device info
    user_agent = request.headers.get("User-Agent")
    parsed_agent = parse(user_agent)
    device_info = {
        "os": parsed_agent.os.family,
        "browser": parsed_agent.browser.family,
        "device": parsed_agent.device.family,
    }

    # Get client IP address
    x_forwarded_for = request.headers.get("X-Forwarded-For")
    client_ip = x_forwarded_for.split(",")[0].strip() if x_forwarded_for else request.client.host

    # Get location info based on client IP
    location_response = requests.get(f"http://ip-api.com/json/{client_ip}")
    location = location_response.json() if location_response.status_code == 200 else {}

    device_info_json = json.dumps(device_info)
    location_json = json.dumps(location)

    # Create the search query record in the database
    query_add_search = UserSearchQuery(
        user_id=user_id,
        search_query=search_data.search_query,
        search_result_count=0,
        client_ip=client_ip,
        device_info=device_info_json,
        location=location_json,
        is_successful=True,
        response_time_ms=0  
    )

    db.add(query_add_search)
    await db.commit()


    search_term = f"%{search_data.search_query}%"
    
    query_for_searching_the_products = await db.execute(
        select(Product)
        .options(selectinload(Product.attributes), selectinload(Product.category), selectinload(Product.brand),selectinload(Product.images),selectinload(Product.productdiscounts))
        .where(
            or_(
                Product.product_name.ilike(search_term),
                Product.description.ilike(search_term),
                Product.attributes.any(ProductAttribute.attribute_value.ilike(search_term)),
                Product.brand.has(Brand.brandName.ilike(search_term)),
                Product.category.has(Category.category_name.ilike(search_term))
            )
        )
    )

    the_data_we_got = query_for_searching_the_products.scalars().all()

    end_time = time.perf_counter()
    response_time_ms = (end_time - start_time) * 1000
    query_add_search.response_time_ms = response_time_ms 
    await db.commit()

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
        } for product in the_data_we_got
    ]

@router.get('')
async def get_serach_query(search_query : Optional[str] = None,db : AsyncSession = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    result = await db.execute(select(User).where(User.email == current_user.email))
    user = result.scalars().first()

    base_query = select(UserSearchQuery)

    if search_query:
        base_query = base_query.where(UserSearchQuery.search_query.ilike(f"%{search_query}%"))

    base_query = base_query.order_by(
        case(
            (UserSearchQuery.user_id == user.user_id, 1),
            else_=0
        ).desc(),
        desc(UserSearchQuery.search_timestamp)
    )
    
    query_for_searched_query = await db.execute(base_query)
    the_data_got_ = query_for_searched_query.scalars().all()

    seen = set()
    final_array = []

    for item in the_data_got_:
        if item.search_query not in seen:
            print(item.id)
            seen.add(item.search_query)
            final_array.append(item)
     
    return final_array