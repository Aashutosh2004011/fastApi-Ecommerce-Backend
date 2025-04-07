from pydantic import BaseModel, EmailStr, constr,HttpUrl,Field,conint
from typing import Optional, List,Annotated,Dict
from datetime import datetime,date
from ..database.model import User


class UserBase(BaseModel):
    first_name: Annotated[str, constr(max_length=50)]
    last_name: Annotated[str, constr(max_length=50)]
    email: EmailStr
    password: Annotated[str, constr(max_length=255)]
    phone_number: Optional[Annotated[str, constr(max_length=20)]] = None
    address: Optional[str] = None
    city: Optional[Annotated[str, constr(max_length=50)]] = None
    state: Optional[Annotated[str, constr(max_length=50)]] = None
    country: Optional[Annotated[str, constr(max_length=50)]] = None
    zip_code: Optional[Annotated[str, constr(max_length=20)]] = None

class UserCreate(UserBase):
    pass  

class UserRead(UserBase):
    user_id: int
    first_name: Annotated[str, constr(max_length=50)]
    last_name: Annotated[str, constr(max_length=50)]
    email: EmailStr
    password: Annotated[str, constr(max_length=255)]
    phone_number: Optional[Annotated[str, constr(max_length=20)]] = None
    address: Optional[str] = None
    city: Optional[Annotated[str, constr(max_length=50)]] = None
    state: Optional[Annotated[str, constr(max_length=50)]] = None
    country: Optional[Annotated[str, constr(max_length=50)]] = None
    zip_code: Optional[Annotated[str, constr(max_length=20)]] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        orm_mode = True
        from_attributes = True

class UserUpdate(BaseModel):
    first_name: Optional[Annotated[str, constr(max_length=50)]]
    last_name: Optional[Annotated[str, constr(max_length=50)]]
    phone_number: Optional[Annotated[str, constr(max_length=20)]]
    address: Optional[str]
    city: Optional[Annotated[str, constr(max_length=50)]]
    state: Optional[Annotated[str, constr(max_length=50)]]
    country: Optional[Annotated[str, constr(max_length=50)]]
    zip_code: Optional[Annotated[str, constr(max_length=20)]]
    updated_at: datetime = datetime.utcnow()

class Login(BaseModel):
    email : str
    password : str


class Token(BaseModel):
    access_token: str
    token_type: str
    user_id: int

class TokenData(BaseModel):
    email: Optional[str] = None
    user: Optional[UserRead] = None 

class RoleBase(BaseModel):
    role_name: Annotated[str,constr(max_length=50)]
    permissions: Optional[Dict[str, bool]] 

    class Config:
        orm_mode = True

class RoleCreate(RoleBase):
    pass

class RoleUpdate(BaseModel):
    role_name: Optional[Annotated[str,constr(max_length=50)]] = None
    permissions: Optional[Dict[str, bool]] = None

    class Config:
        orm_mode = True

class RoleResponse(RoleBase):
    role_id: int


class UserRoleCreate(BaseModel):
    user_id: int
    role_id: int

class UserRoleUpdate(BaseModel):
    user_id: Optional[int] = None
    role_id: Optional[int] = None

class UserRoleResponse(BaseModel):
    user_role_id: int
    user_id: int
    role_id: int

    class Config:
        orm_mode = True

class CategoryCreate(BaseModel):
    category_name: str
    description: Optional[str] = None
    parent_id: Optional[int] = None

class CategoryUpdate(BaseModel):
    category_name: Optional[str] = None
    description: Optional[str] = None
    parent_id: Optional[int] = None

class CategoryResponse(BaseModel):
    category_id: int
    category_name: str
    description: Optional[str] = None
    parent_id: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    children: List['CategoryResponse'] = []

    class Config:
        orm_mode = True

class ProductImageResponse(BaseModel):
    image_id: int  # Changed from product_image_id to match SQLAlchemy model
    product_id: int
    image_url: str  # Changed from HttpUrl to str since we're constructing URLs
    alt_text: Optional[str]
    created_at: datetime

    class Config:
        orm_mode = True

class ProductAttributeCreate(BaseModel):
    attribute_id : Optional[int] = None
    product_id : int
    attribute_name: str = Field(..., max_length=50)
    attribute_value: str = Field(..., max_length=100)
    class Config:
        orm_mode = True
        
class ProductAttributeResponse(BaseModel):
    attribute_id: Optional[int]
    product_id: int
    attribute_name: str
    attribute_value: str

    class Config:
        orm_mode = True
        
class ProductCreate(BaseModel):
    category_id: int
    product_name: str = Field(..., min_length=1, max_length=100)  # Match SQLAlchemy length
    description: Optional[str] = None
    price: float = Field(..., gt=0)
    stock: int = Field(0, ge=0)
    status: str = Field('Active', pattern='^(Active|Inactive)$')
    attributes: Optional[List[ProductAttributeCreate]] = []

class ProductResponse(BaseModel):
    product_id: int
    category_id: int
    product_name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    price: float = Field(..., gt=0)
    stock: int = Field(0, ge=0)
    status: str = Field('Active', pattern='^(Active|Inactive)$')
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    images: List[ProductImageResponse] = []

    class Config:
        orm_mode = True

class ProductAttributeUpdate(BaseModel):
    attribute_id: Optional[int]  # Make attribute_id optional
    product_id: int
    attribute_name: str
    attribute_value: str
    
class ProductUpdate(BaseModel):
    category_id: int
    product_name: str = Field(..., min_length=1, max_length=100)  
    description: Optional[str] = None
    price: float = Field(..., gt=0)
    stock: int = Field(0, ge=0)
    status: str = Field('Active', pattern='^(Active|Inactive)$')
    images: List[ProductImageResponse] = []
    attributes: Optional[List[ProductAttributeUpdate]] = []
    class Config:
        orm_mode = True
        
class QuantityUpdate(BaseModel):
    quantity: int

class InventoryCreateSchema(BaseModel):
    product_id: int
    quantity_in_stock: int = Field(default=0)

    class Config:
        orm_mode = True

class InventoryUpdateSchema(BaseModel):
    quantity_in_stock: Optional[int] = None

    class Config:
        orm_mode = True

class InventoryResponseSchema(BaseModel):
    inventory_id: int
    product_id: int
    quantity_in_stock: int
    last_updated: Optional[datetime] = None

    class Config:
        orm_mode = True

class OrderItemCreateSchema(BaseModel):
    product_id: int
    quantity: int
    price: float = Field(..., gt=0)
    total_price: float = Field(..., gt=0)

    class Config:
        orm_mode = True

class OrderItemResponseSchema(OrderItemCreateSchema):
    order_item_id: int
    order_id: int

class DiscountCreate(BaseModel):
    coupon_id : int
    discount_amount : float


class PaymentCreateSchema(BaseModel):
    order_id: int
    user_id: int
    amount: float = Field(..., gt=0)
    payment_method: str
    payment_status: Optional[str] = 'Pending'

    class Config:
        orm_mode = True

class PaymentResponseSchema(BaseModel):
    payment_id: int
    order_id: int
    user_id: int
    amount: float
    payment_date: datetime
    payment_status: str

    class Config:
        orm_mode = True

# class OrderCreateSchema(BaseModel):
#     payment_method: str
#     payment_status: Optional[str] = 'Pending'
#     total_amount: float = Field(..., gt=0)
#     status: Optional[str] = 'Pending'
#     payment_status: Optional[str] = 'Unpaid'
#     order_items: List[OrderItemCreateSchema]
#     discount : Optional[List[DiscountCreate]]
#     class Config:
#         orm_mode = True


# class OrderResponseSchema(OrderCreateSchema):
#     order_id: int
#     order_date: datetime
#     created_at: datetime
#     order_items: List[OrderItemResponseSchema]
#     discount: Optional[DiscountCreate] = None
#     payments: List[PaymentResponseSchema]
    
    
class OrderBaseSchema(BaseModel):
    total_amount: float = Field(..., gt=0)
    status: Optional[str] = 'Pending'
    payment_status: Optional[str] = 'Unpaid'

    class Config:
        orm_mode = True

class OrderCreateSchema(OrderBaseSchema):
    payment_method: str
    order_items: List[OrderItemCreateSchema]
    discount: Optional[List[DiscountCreate]]

class OrderResponseSchema(OrderBaseSchema):
    order_id: int
    user_id: int
    shipping_address: str
    order_date: datetime
    created_at: datetime
    order_items: List[OrderItemResponseSchema]
    discount: Optional[DiscountCreate] = None
    payments: List[PaymentResponseSchema]

class OrderItemUpdateSchema(BaseModel):
    order_item_id: Optional[int]
    product_id: int
    quantity: int
    price: float = Field(..., gt=0)
    total_price: float = Field(..., gt=0)

    class Config:
        orm_mode = True

class OrderUpdateSchema(BaseModel):
    shipping_address: Optional[str]
    total_amount: Optional[float] = Field(None, gt=0)
    status: Optional[str]
    payment_status: Optional[str]
    order_items: Optional[List[OrderItemUpdateSchema]]

    class Config:
        orm_mode = True




class PaymentUpdateSchema(BaseModel):
    payment_status: str
    payment_date : datetime

    class Config:
        orm_mode = True
from datetime import datetime



class UserReviewBase(BaseModel):
    first_name: Annotated[str, constr(max_length=50)]
    last_name: Annotated[str, constr(max_length=50)]

class UserReviewResponse(UserReviewBase): 
    class Config:
        orm_mode = True

class ProductReviewBase(BaseModel):
    product_id: int
    category_id: int
    product_name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None

class ProductReviewResponse(ProductReviewBase):
    class Config:
        orm_mode = True

class ReviewBase(BaseModel):
    product_id: int
    user_id: int
    rating: Annotated[int,conint(ge=1, le=5)]  
    review_text: Optional[str] = None

class ReviewCreate(ReviewBase):
    pass  

class ReviewUpdate(BaseModel):
    rating: Annotated[int,Optional[conint(ge=1, le=5)]] = None
    review_text: Optional[str] = None

class ReviewInDB(ReviewBase):
    review_id: int
    created_at: datetime

    class Config:
        orm_mode = True  

class ReviewResponse(ReviewInDB):
    product: Optional['ProductReviewResponse'] = None  # Response schema for nested Product
    user: Optional['UserReviewResponse'] = None 


class ProductBase(BaseModel):
    product_id: int
    # Add other product-related fields as needed, like `product_name`, `description`, etc.

    class Config:
        orm_mode = True


class WishlistItemBase(BaseModel):
    wishlist_item_id: int
    wishlist_id: int
    product_id: int
    product: Optional[ProductBase]  # To include product details

    class Config:
        orm_mode = True


class WishlistBase(BaseModel):
    wishlist_id: int
    user_id: int
    created_at: datetime
    wishlist_items: List[WishlistItemBase] = []  # List of items in the wishlist

    class Config:
        orm_mode = True

class WishListCreate(BaseModel):
    product_id : int

class DiscountBase(BaseModel):
    discount_id: int
    coupon_id: int
    order_id: int
    discount_amount: float

    class Config:
        orm_mode = True


class CouponBase(BaseModel):
    coupon_id: int
    code: str
    discount_percentage: float
    max_uses: Optional[int] = None
    expiry_date: Optional[date] = None
    is_active: bool
    discounts: Optional[List[DiscountBase]] = None # List of related discounts

    class Config:
        orm_mode = True


class CouponCreate(BaseModel):
    code: str
    discount_percentage: float
    max_uses: Optional[int] = None
    expiry_date: Optional[date] = None
    is_active: Optional[bool] = True


class DiscountCreate(BaseModel):
    coupon_id: int
    order_id: int
    discount_amount: float

class CouponUpdate(BaseModel):
    code: Optional[str] = None
    discount_percentage: Optional[float] = None
    max_uses: Optional[int] = None
    expiry_date: Optional[date] = None
    is_active: Optional[bool] = None
    discounts: Optional[List[DiscountBase]] = [] 


class RecommendationRequest(BaseModel):
    # user_id: int
    product_id: int

class CartItemBase(BaseModel):
    product_id: int
    quantity: int

class CartItemCreate(CartItemBase):
    pass

class CartItemResponse(CartItemBase):
    cart_item_id: int
    cart_id: int
    
    class Config:
        orm_mode = True

class CartBase(BaseModel):
    pass

class CartCreate(CartBase):
    cart_items : Optional[List[CartItemCreate]]
    pass

class CartResponse(CartBase):
    cart_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    cart_items: List[CartItemResponse] = []

    class Config:
        orm_mode = True

class UserAddressBase(BaseModel):
    address: str = Field(..., description="The address details of the user")
    city: str = Field(..., max_length=50, description="The city of the user address")
    state: str = Field(..., max_length=50, description="The state of the user address")
    country: str = Field(..., max_length=50, description="The country of the user address")
    zip_code: str = Field(..., max_length=20, description="The postal code for the user address")
    is_default: Optional[bool] = Field(default=False, description="Indicates if this is the default address")

class UserAddressCreate(UserAddressBase):
    pass

class UserAddressSetDefault(BaseModel):
    is_default: bool

class UserAddressResponse(UserAddressBase):
    address_id: int = Field(..., description="The unique ID of the address")

    class Config:
        orm_mode = True


class ProductDiscountBaseSchema(BaseModel):
    product_id: int = Field(..., description="Foreign key referencing the product ID")
    discount_type: str = Field(..., description="Type of discount, e.g., 'percentage' or 'fixed'")
    discount_value: float = Field(..., description="Value of the discount, as a percentage or fixed amount")
    start_date: datetime = Field(default_factory=datetime.utcnow, description="Start date of the discount")
    end_date: Optional[datetime] = Field(None, description="End date of the discount; null for permanent discounts")
    description: Optional[str] = Field(None, description="Optional description of the discount")

    class Config:
        orm_mode = True


class ProductDiscountCreateSchema(ProductDiscountBaseSchema):
    """Schema for creating a new ProductDiscount."""
    # All fields are required (except optional ones with default values).


class ProductDiscountUpdateSchema(BaseModel):
    """Schema for updating an existing ProductDiscount."""
    product_id: Optional[int] = Field(None, description="Foreign key referencing the product ID")
    discount_type: Optional[str] = Field(None, description="Type of discount, e.g., 'percentage' or 'fixed'")
    discount_value: Optional[float] = Field(None, description="Value of the discount, as a percentage or fixed amount")
    start_date: Optional[datetime] = Field(None, description="Start date of the discount")
    end_date: Optional[datetime] = Field(None, description="End date of the discount; null for permanent discounts")
    description: Optional[str] = Field(None, description="Optional description of the discount")

    class Config:
        orm_mode = True


class UserSearchQueryBase(BaseModel):
    search_query: str

class UserSearchQueryCreate(UserSearchQueryBase):
    pass  

class UserSearchQueryResponse(UserSearchQueryBase):
    id: int                            
    search_timestamp: datetime         

    class Config:
        orm_mode = True 
        
        
class UserViewBase(BaseModel):
    user_id: int
    product_id: int
    view_timestamp: datetime
    duration: Optional[int]

class UserViewCreate(BaseModel):
    product_id: int
    duration: Optional[int]
    
    class Config:
        orm_mode = True 

class UserViewResponse(UserViewBase):
    view_id: int

    class Config:
        orm_mode = True