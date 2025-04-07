from fastapi import APIRouter, Depends, HTTPException, Query, status, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import and_ , or_
from sqlalchemy import select,delete
from typing import List,Optional
from ..database.database import get_DB
import json
from ..database.model import Product, ProductImage,ProductAttribute,Category,ProductDiscount,Review,Brand,Review
from ..database.schema import ProductCreate, ProductResponse,Login,ProductUpdate,ProductAttributeCreate,CategoryResponse,TokenData
from ..authentication.authentication import get_current_user,get_current_user_optional
import os
import uuid

router = APIRouter(
    tags=["products"],
    prefix="/products"
)

HTTP_IMAGE_URL = 'http://localhost:8000/uploads'
BASE_UPLOAD_DIRECTORY = 'uploaded_images/'

@router.post("/", 
    status_code=status.HTTP_201_CREATED,
    summary="Create a new product with multiple images",
    description="Create a new product with product details and multiple image uploads. Images must be in jpg, jpeg, png, or gif format."
)
async def create_product(
    product_data: str = Form(..., description="Product details in JSON format"),
    files: List[UploadFile] = File(
        default=None,
        description="Multiple image files",
        media_type="image/*"
    ),
    db: AsyncSession = Depends(get_DB),
    current_user: Optional[TokenData] = Depends(get_current_user_optional)
):
    try:
       
        product_dict = json.loads(product_data)
        product = ProductCreate(**product_dict)

        category = await db.execute(select(Category).where(Category.category_id == product.category_id))
        category_data = category.scalars().first()
        if not category_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The specified category_id does not exist."
            )
        new_product = Product(
            category_id=product.category_id,
            product_name=product.product_name,
            description=product.description,
            price=product.price,
            stock=product.stock,
            status=product.status
        )
        
        db.add(new_product)
        await db.commit()
        await db.refresh(new_product)

        if product.attributes:
            for attr in product.attributes:
                new_attribute = ProductAttribute(
                    product_id=new_product.product_id,
                    attribute_name=attr.attribute_name,
                    attribute_value=attr.attribute_value
                )
                db.add(new_attribute)
    
            await db.commit()

        if files:
            upload_directory = os.path.join(BASE_UPLOAD_DIRECTORY, str(new_product.product_id))
            os.makedirs(upload_directory, exist_ok=True)

            for file in files:
                if not file.content_type.startswith("image/"):
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"File {file.filename} is not an image."
                    )

                file_extension = file.filename.split(".")[-1].lower()
                if file_extension not in ['jpg', 'jpeg', 'png', 'gif']:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Unsupported file type: {file_extension}"
                    )

                file_name = f"{uuid.uuid4()}.{file_extension}"
                file_path = os.path.join(upload_directory, file_name)

                contents = await file.read()
                with open(file_path, "wb") as buffer:
                    buffer.write(contents)

                # Create image record
                new_image = ProductImage(
                    product_id=new_product.product_id,
                    image_url=f"{HTTP_IMAGE_URL}/{new_product.product_id}/{file_name}",
                    alt_text=product.product_name
                )
                print(f"{HTTP_IMAGE_URL}/{new_product.product_id}/{file_name}")
                db.add(new_image)

            await db.commit()

        # Load and return product with images
        query = select(Product).options(
            selectinload(Product.images),
            selectinload(Product.attributes)
        ).where(Product.product_id == new_product.product_id)
        result = await db.execute(query)
        product_with_images = result.scalars().first()

        if not product_with_images:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found after creation"
            )

        return product_with_images

    except ValueError as ve:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(ve)
        )
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.put('/{id}')
async def update_product(id: int,request : str= Form(...,description="update the products"), files: List[UploadFile] = File(
        default=None,
        description="Multiple image files",
        media_type="image/*"
    ),db :AsyncSession = Depends(get_DB),current_user : Optional[TokenData] = Depends(get_current_user_optional)):

    product_dict = json.loads(request)
    product = ProductUpdate(**product_dict)
    # print("yoo00",product)

    find_for_update = await db.execute(select(Product).where(Product.product_id == id))
    found_product = find_for_update.scalars().first()
    # print("yoo",found_product)
    if not found_product:
        raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found"
            )
    found_product.category_id = product.category_id
    found_product.product_name = product.product_name
    found_product.description=product.description,
    found_product.price=product.price,
    found_product.stock=product.stock,
    found_product.status=product.status

    # print("778787",product.images)

    await db.commit()
    await db.refresh(found_product)

    query = (
            select(Product)
            .options(selectinload(Product.images),selectinload(Product.attributes))
            .where(Product.product_id == id)
        )
    
    result = await db.execute(query)
    already_existing_product= result.unique().scalar_one_or_none()
   
    image_ids_list = [img.product_image_id for img in already_existing_product.images]
    print("Existing image IDs:", image_ids_list)

    sent_images_id_list =  [sent_image.image_id for sent_image in product.images] 
    print("how are you iii?", sent_images_id_list)

    ids_to_delete = list(set(image_ids_list) - set(sent_images_id_list))
    print("IDs to delete:", ids_to_delete)

    # attributes_id = [attr.attribute_id for attr in already_existing_product.attributes]
    # print("Existing image IDs:", attributes_id)

    # sent_attributes_id = [attr.attribute_id for attr in product.attributes]
    # print("Existing image IDs:", sent_attributes_id)

    # ids_to_delete_attr = list(set(attributes_id) - set(sent_attributes_id))
    # print("Existing image IDs:", ids_to_delete_attr)

    # if ids_to_delete_attr:
    #     delete_stmt = delete(ProductAttribute).where(
    #         ProductAttribute.attribute_id.in_(ids_to_delete_attr)
    #     )
    #     await db.execute(delete_stmt)
    #     await db.commit()

    existing_attributes = {attr.attribute_id: attr for attr in already_existing_product.attributes}
    sent_attributes = {attr.attribute_id: attr for attr in product.attributes if attr.attribute_id is not None}
    
    for attr_id, sent_attr in sent_attributes.items():
        if attr_id in existing_attributes:
            existing_attr = existing_attributes[attr_id]
            existing_attr.attribute_name = sent_attr.attribute_name
            existing_attr.attribute_value = sent_attr.attribute_value
    
    new_attributes = [attr for attr in product.attributes if attr.attribute_id is None]
    for new_attr in new_attributes:
        attribute = ProductAttribute(
            product_id=id,
            attribute_name=new_attr.attribute_name,
            attribute_value=new_attr.attribute_value
        )
        db.add(attribute)

    ids_to_delete_attr = list(set(existing_attributes.keys()) - set(sent_attributes.keys()))
    if ids_to_delete_attr:
        delete_stmt = delete(ProductAttribute).where(
            ProductAttribute.attribute_id.in_(ids_to_delete_attr)
        )
        await db.execute(delete_stmt)

    await db.commit()

    if ids_to_delete:
        delete_stmt = delete(ProductImage).where(
            ProductImage.product_image_id.in_(ids_to_delete)
        )
        await db.execute(delete_stmt)
        await db.commit()

    if files:
            upload_directory = os.path.join(BASE_UPLOAD_DIRECTORY, str(found_product.product_id))
            os.makedirs(upload_directory, exist_ok=True)

            for file in files:
                if not file.content_type.startswith("image/"):
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"File {file.filename} is not an image."
                    )

                file_extension = file.filename.split(".")[-1].lower()
                if file_extension not in ['jpg', 'jpeg', 'png', 'gif']:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Unsupported file type: {file_extension}"
                    )

                file_name = f"{uuid.uuid4()}.{file_extension}"
                file_path = os.path.join(upload_directory, file_name)

                contents = await file.read()
                with open(file_path, "wb") as buffer:
                    buffer.write(contents)

                # Create image record
                new_image = ProductImage(
                    product_id=found_product.product_id,
                    image_url=f"{HTTP_IMAGE_URL}/{found_product.product_id}/{file_name}",
                    alt_text=product.product_name
                )
                print(f"{HTTP_IMAGE_URL}/{found_product.product_id}/{file_name}")
                db.add(new_image)

            await db.commit()



    if not already_existing_product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Product with ID {id} not found"
            )
    
    # response_data = {
    #         "product_id": already_existing_product.product_id,
    #         "category_id": already_existing_product.category_id,
    #         "product_name": already_existing_product.product_name,
    #         "description": already_existing_product.description,
    #         "price": float(already_existing_product.price),  
    #         "stock": already_existing_product.stock,
    #         "status": already_existing_product.status,
    #         "created_at": already_existing_product.created_at,
    #         "updated_at": already_existing_product.updated_at,
    #         "images": [
    #             {
    #                 "image_id": img.product_image_id,
    #                 "product_id": img.product_id,
    #                 "image_url": img.image_url,
    #                 "alt_text": img.alt_text,
    #                 "created_at": img.created_at
    #             } for img in already_existing_product.images
    #         ]
    #     }
        
    return {"detail" : "Product Updated successfully"}

@router.get('/{id}')
async def get_product_by_id(
    id: int,
    db: AsyncSession = Depends(get_DB)
):
    try:
        print("🚀 ~ id:", id)
        query = (
            select(Product)
            .options(selectinload(Product.images),selectinload(Product.attributes),selectinload(Product.productdiscounts),selectinload(Product.reviews).selectinload(Review.user))
            .where(Product.product_id == id)
        )
        print("iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii",query)
        
        result = await db.execute(query)
        product = result.unique().scalar_one_or_none()
        
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Product with ID {id} not found"
            )
            
        response_data = {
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
                } for img in product.images
            ],
            "attributes" : [
                {
                    "attribute_id": attr.attribute_id,
                    "product_id": attr.product_id,
                    "attribute_name": attr.attribute_name,
                    "attribute_value": attr.attribute_value
                } for attr in product.attributes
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
            "productreviews" : [
                {
                    "review_id" : disc.review_id,
                    "product_id": disc.product_id,
                    "rating" : disc.rating,
                    "review_text" : disc.review_text,
                    "user": {
                "first_name": disc.user.first_name,
                "last_name": disc.user.last_name,
            }
                } for disc in product.reviews or []
            ]
        }
        
        return [response_data]
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.get('/')
async def get_all_product(brandName: List[str] = Query(default=[]),price : float = None,ratings : int = None,db : AsyncSession = Depends(get_DB)):
    query = select(Product).options(
    selectinload(Product.reviews),
    selectinload(Product.brand),
    selectinload(Product.images),
    selectinload(Product.attributes),
    selectinload(Product.productdiscounts)
    )
    
    filters = []

    if brandName:
        filters.append(Product.brand.has(Brand.brandName.in_(brandName)))
    
    if price:
        filters.append(Product.price <= price)  

    if ratings is not None:
        filters.append(Product.reviews.any(Review.rating >= ratings))

    if filters:
        query = query.where(and_(*filters))

    get_all_data = await db.execute(query)
    got_all_data = get_all_data.scalars().all()
    
    for item in got_all_data:
        print("7387383783738378373837837383738",item.brand.brandId)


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
        } for product in got_all_data
    ]

@router.delete('/{id}')
async def delete_all_product(id: int,db : AsyncSession = Depends(get_DB)):
    # delete_stmt = delete(ProductImage).where(
    #         ProductImage.product_image_id.in_(ids_to_delete)
    #     )
    #     await db.execute(delete_stmt)
    #     await db.commit()

    
    delete_product_image = delete(ProductImage).where(
        ProductImage.product_id == id
    )
    await db.execute(delete_product_image)
    await db.commit()

    delete_product_image = delete(ProductAttribute).where(
        ProductAttribute.product_id == id
    )
    await db.execute(delete_product_image)
    await db.commit()

    delete_product_image = delete(ProductDiscount).where(
        ProductDiscount.product_id == id
    )
    await db.execute(delete_product_image)
    await db.commit()

    delete_product = delete(Product).where(
        Product.product_id == id
    )

    await db.execute(delete_product)
    await db.commit()

    return {"detail" : "Product has been deleted successfully"}


@router.get('/filterProduct/')
async def filter_product(brandName: List[str] = Query(default=[]),price : float = None,ratings : int = None,db : AsyncSession = Depends(get_DB)):
    print("🚀 ~ brandName:", brandName)
    print("🚀 ~ brandName:", price)
    print("🚀 ~ brandName:", ratings)
    query = select(Product).options(
    selectinload(Product.reviews),
    selectinload(Product.brand),
    selectinload(Product.images),
    selectinload(Product.attributes),
    selectinload(Product.productdiscounts)
)
    
    filters = []

    if brandName:
        filters.append(Product.brand.has(Brand.brandName.in_(brandName)))
    
    if price:
        filters.append(Product.price <= price)  

    if ratings is not None:
        filters.append(Product.reviews.any(Review.rating >= ratings))

    if filters:
        query = query.where(and_(*filters))

    query_for_getting_all_product = await db.execute(query)
    data_for_this_query = query_for_getting_all_product.scalars().all()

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
            ]
        } for product in data_for_this_query
    ]

    pass


@router.get('/searchedproducts/')
async def searched_products_function(searchParams : str,db : AsyncSession = Depends(get_DB)):
    query = await db.execute(select(Product).options(selectinload(Product.attributes),selectinload(Product.brand)).where(
        or_(
            Product.product_name.ilike(f"%{searchParams}%"),
            Product.description.ilike(f"%{searchParams}%"),
            Product.attributes.any(ProductAttribute.attribute_value.ilike(f"%{searchParams}%")),
            Product.brand.has(Brand.brandName.ilike(f"%{searchParams}%"))
        )
    ))
    queryed_data = query.scalars().all()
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
        } for product in queryed_data
    ]



@router.get('/navbar/nav')
async def getnavbar_menu(
    db: AsyncSession = Depends(get_DB)      
):
    try:
        # Execute the query to fetch all categories     

        queryfornavbarData = await db.execute(select(Product))
        navbar_data_from_queryyy = queryfornavbarData.scalars().all()

        unique_ids = set()  

        for ele in navbar_data_from_queryyy:
            if ele.category_id not in unique_ids:
                unique_ids.add(ele.category_id)

            
        queryfornavbar = await db.execute(select(Category))
        navbar_data_from_query = queryfornavbar.scalars().all()

        def build_tree(data, parent_id=None):
            tree = []
            for category in data:
                if category.parent_id == parent_id:
                    children = build_tree(data, category.category_id)
                    if children:
                        filterd_child = []
                        for item in children:
                            if item.category_id in unique_ids:
                                filterd_child.append(item)
                        category.children = filterd_child
                            
                    tree.append(category)
            return tree

        # Create the hierarchical tree structure
        category_tree = build_tree(navbar_data_from_query)
             
        # Return the nested data
        return category_tree
    except Exception as e:
        # Handle potential errors
        print(f"Error fetching navbar menu: {e}")
        return {"error": "Failed to fetch navbar menu"}


{
  "category_id": 1,
  "product_name": "Test Product",
  "description": "Test Description",
  "price": 99.99,
  "stock": 10,
  "status": "Active"
}

{
  "product_id": 14,
  "category_id": 3,
  "product_name": "Test Product",
  "description": "Test Description",
  "price": 99.99,
  "stock": 10,
  "status": "Active",
  "created_at": "2024-11-03T02:03:25",
  "updated_at": "null",
  "images": [
    {
      "image_id": 11,
      "product_id": 14,
      "image_url": "http://localhost:8000/uploads/14/1e57ad9c-a5d1-4637-9733-f094417e09ea.jpg",
      "alt_text": "Test Product",
      "created_at": "2024-11-03T02:03:25"
    }
  ]
}

{
  "product_id": 17,
  "category_id": 3,
  "product_name": "Red Jordans",
  "description": "High-quality Shoes.",
  "price": 99.99,
  "stock": 50,
  "status": "Active",
  "created_at": "2024-11-03T03:16:14",
  "updated_at": "2024-11-03T04:26:01",
  "images": [
    {
      "image_id": 16,
      "product_id": 17,
      "image_url": "http://localhost:8000/uploads/17/9db50dc7-bf87-4d6b-bee5-273b1687d701.jpg",
      "alt_text": "Wireless Bluetooth Headphones",
      "created_at": "2024-11-03T03:16:15"
    },
    {
      "image_id": 21,
      "product_id": 17,
      "image_url": "http://localhost:8000/uploads/17/6b99d80a-84df-4a5b-926a-d6590eb4cd30.jpg",
      "alt_text": "Wireless Bluetooth Headphones",
      "created_at": "2024-11-03T04:26:02"
    }
  ],
  "attributes": [
    {
      "attribute_id": 3,
      "product_id": 17,
      "attribute_name": "Color",
      "attribute_value": "Black"
    },
    {
      "attribute_id": 4,
      "product_id": 17,
      "attribute_name": "Battery Life",
      "attribute_value": "20 hours"
    },
    {
      "attribute_id": 5,
      "product_id": 17,
      "attribute_name": "BluetoothVersion",
      "attribute_value": "5.0"
    },
    {
      "attribute_id": "null", 
      "product_id": 17,
      "attribute_name": "Version",
      "attribute_value": "Theta"
    }
  ]
}


{
  "category_id": 8,
  "product_name": "Red Jordans",
  "description": "Best Shoes Brand In The Market.",
  "price": 99.99,
  "stock": 10,
  "status": "Available",
  "attributes": [
    {
      "attribute_name": "Color",
      "attribute_value": "Red"
    },
    {
      "attribute_name": "Size",
      "attribute_value": "Large"
    }
  ]
}
