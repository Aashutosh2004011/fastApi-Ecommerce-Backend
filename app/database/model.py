from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import (
    Column, Integer, String, Float, ForeignKey, DateTime, Text, Boolean, JSON,Date, Boolean
)
from sqlalchemy.orm import relationship
from datetime import datetime
from sqlalchemy.orm import registry

mapper_registry = registry()

Base = declarative_base()


class User(Base):
    __tablename__ = 'Users'
    __mapper_args__ = {'polymorphic_identity': 'user'}

    user_id = Column(Integer, primary_key=True, autoincrement=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    phone_number = Column(String(20))
    address = Column(Text)
    city = Column(String(50))
    state = Column(String(50))
    country = Column(String(50))
    zip_code = Column(String(20))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)

    orders = relationship('Order', back_populates='user')
    usersearchquery = relationship('UserSearchQuery', back_populates='user')
    reviews = relationship('Review', back_populates='user')
    wishlist = relationship('Wishlist', uselist=False, back_populates='user')
    payments = relationship('Payment', back_populates='user')
    user_roles = relationship('UserRole', back_populates='user')
    views = relationship('UserView',back_populates='user')


class UserSearchQuery(Base):
    __tablename__ = "user_search_queries"

    id = Column(Integer, primary_key=True, index=True)  
    user_id = Column(Integer, ForeignKey("Users.user_id"), nullable=True)  
    search_query = Column(String(255), nullable=False)  
    search_timestamp = Column(DateTime, default=datetime.utcnow)
    search_result_count = Column(Integer, nullable=True)
    client_ip = Column(String(45), nullable=True)
    device_info = Column(JSON, nullable=True)
    location = Column(JSON, nullable=True)
    is_successful = Column(Boolean, default=True)
    response_time_ms = Column(Integer, nullable=True) 

    user = relationship('User', back_populates='usersearchquery')


class Role(Base):
    __tablename__ = 'roles'
    
    role_id = Column(Integer, primary_key=True, autoincrement=True)
    role_name = Column(String(50), nullable=False)
    permissions = Column(JSON)

    user_roles = relationship('UserRole', back_populates='role')

class UserRole(Base):
    __tablename__ = 'user_roles'
    
    user_role_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('Users.user_id'), nullable=False)
    role_id = Column(Integer, ForeignKey('roles.role_id'), nullable=False)

    user = relationship('User',back_populates='user_roles')
    role = relationship('Role',back_populates='user_roles')

class Category(Base):
    __tablename__ = 'categories'
    
    category_id = Column(Integer, primary_key=True, autoincrement=True)
    parent_id = Column(Integer, ForeignKey('categories.category_id'),nullable=True)
    category_name = Column(String(100), nullable=False)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)
    
    parent = relationship('Category', remote_side=[category_id])
    products = relationship('Product', back_populates='category')
    brand = relationship('Brand',back_populates='category')


class Brand(Base):

    __tablename__ = 'brand'

    brandId = Column(Integer,primary_key=True,autoincrement=True)
    brandName = Column(String(500),nullable=False)
    category_id = Column(Integer, ForeignKey('categories.category_id'),nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    product = relationship('Product', back_populates='brand')
    category = relationship('Category', back_populates='brand')



class Product(Base):
    __tablename__ = 'products'
    
    product_id = Column(Integer, primary_key=True, autoincrement=True)
    category_id = Column(Integer, ForeignKey('categories.category_id'))
    brand_id = Column(Integer, ForeignKey('brand.brandId'))
    product_name = Column(String(100), nullable=False)
    description = Column(Text)
    price = Column(Float, nullable=False)
    stock = Column(Integer, default=0)
    status = Column(String(20), default='Active')
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)
    
    category = relationship('Category', back_populates='products')
    images = relationship('ProductImage', back_populates='product')
    attributes = relationship('ProductAttribute', back_populates='product')
    reviews = relationship('Review', back_populates='product')
    order_items = relationship('OrderItem', back_populates='product')
    views = relationship('UserView',back_populates='product')
    productdiscounts = relationship('ProductDiscount',back_populates='product')
    brand = relationship('Brand',back_populates='product')




class ProductImage(Base):
    __tablename__ = 'product_images'
    
    product_image_id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer, ForeignKey('products.product_id'))
    image_url = Column(String(255), nullable=False)
    alt_text = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    product = relationship('Product', back_populates='images')

class ProductAttribute(Base):
    __tablename__ = 'product_attributes'
    
    attribute_id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer, ForeignKey('products.product_id'))
    attribute_name = Column(String(50), nullable=False)
    attribute_value = Column(String(100), nullable=False)
    
    product = relationship('Product', back_populates='attributes')

class ProductDiscount(Base):
    __tablename__ = 'productdiscounts'
    
    discount_id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer, ForeignKey('products.product_id'), nullable=False)
    discount_type = Column(String(50), nullable=False)  # e.g., 'percentage' or 'fixed'
    discount_value = Column(Float, nullable=False)  # Percentage or Amount
    start_date = Column(DateTime, default=datetime.utcnow)
    end_date = Column(DateTime, nullable=True)  # Can be null for permanent discounts
    description = Column(String(255), nullable=True)
    
    product = relationship("Product", back_populates="productdiscounts")

class Inventory(Base):
    __tablename__ = 'inventory'
    
    inventory_id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer, ForeignKey('products.product_id'))
    quantity_in_stock = Column(Integer, default=0)
    last_updated = Column(DateTime, onupdate=datetime.utcnow)
    
    product = relationship('Product')


class Order(Base):
    __tablename__ = 'orders'
    
    order_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('Users.user_id'))
    order_date = Column(DateTime, default=datetime.utcnow)
    shipping_address = Column(Text, nullable=False)
    total_amount = Column(Float, nullable=False)
    status = Column(String(20), default='Pending')
    payment_status = Column(String(20), default='Unpaid')
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship('User', back_populates='orders')
    order_items = relationship('OrderItem', back_populates='order')

class OrderItem(Base):
    __tablename__ = 'order_items'
    
    order_item_id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey('orders.order_id'))
    product_id = Column(Integer, ForeignKey('products.product_id'))
    quantity = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)
    total_price = Column(Float, nullable=False)
    
    order = relationship('Order', back_populates='order_items')
    product = relationship('Product', back_populates='order_items')


class Payment(Base):
    __tablename__ = 'payments'
    
    payment_id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey('orders.order_id'))
    user_id = Column(Integer, ForeignKey('Users.user_id'))
    amount = Column(Float, nullable=False)
    payment_method = Column(String(50), nullable=False)
    payment_date = Column(DateTime, default=datetime.utcnow)
    payment_status = Column(String(20), default='Pending')
    
    order = relationship('Order')
    user = relationship('User', back_populates='payments')

class Review(Base):
    __tablename__ = 'reviews'
    
    review_id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer, ForeignKey('products.product_id'))
    user_id = Column(Integer, ForeignKey('Users.user_id'))
    rating = Column(Integer, nullable=False)
    review_text = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    product = relationship('Product', back_populates='reviews')
    user = relationship('User', back_populates='reviews')

class Wishlist(Base):
    __tablename__ = 'wishlist'
    
    wishlist_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('Users.user_id'))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship('User', back_populates='wishlist')
    wishlist_items = relationship('WishlistItem', back_populates='wishlist')


class WishlistItem(Base):
    __tablename__ = 'wishlist_items'
    
    wishlist_item_id = Column(Integer, primary_key=True, autoincrement=True)
    wishlist_id = Column(Integer, ForeignKey('wishlist.wishlist_id'))
    product_id = Column(Integer, ForeignKey('products.product_id'))
    
    wishlist = relationship('Wishlist', back_populates='wishlist_items')
    product = relationship('Product')


class Coupon(Base):
    __tablename__ = 'coupons'
    
    coupon_id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(50), unique=True, nullable=False)
    discount_percentage = Column(Float, nullable=False)
    max_uses = Column(Integer)
    expiry_date = Column(Date)
    is_active = Column(Boolean, default=True)
    
    discounts = relationship('Discount', back_populates='coupon')


class Discount(Base):
    __tablename__ = 'discounts'
    
    discount_id = Column(Integer, primary_key=True, autoincrement=True)
    coupon_id = Column(Integer, ForeignKey('coupons.coupon_id'))
    order_id = Column(Integer, ForeignKey('orders.order_id'))
    discount_amount = Column(Float, nullable=False)
    
    coupon = relationship('Coupon', back_populates='discounts')
    order = relationship('Order')


class Shipping(Base):
    __tablename__ = 'shipping'
    
    shipping_id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey('orders.order_id'))
    shipping_method = Column(String(50), nullable=False)
    shipping_cost = Column(Float, nullable=False)
    tracking_number = Column(String(100))
    estimated_delivery = Column(Date)
    delivery_status = Column(String(20), default='Pending')
    
    order = relationship('Order')


class UserAddress(Base):
    __tablename__ = 'user_addresses'
    
    address_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('Users.user_id'))
    address = Column(Text, nullable=False)
    city = Column(String(50), nullable=False)
    state = Column(String(50), nullable=False)
    country = Column(String(50), nullable=False)
    zip_code = Column(String(20), nullable=False)
    is_default = Column(Boolean, default=False)
    
    user = relationship('User')


class AuditLog(Base):
    __tablename__ = 'audit_logs'
    
    log_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('Users.user_id'))
    action = Column(String(100), nullable=False)
    action_date = Column(DateTime, default=datetime.utcnow)
    details = Column(Text)
    
    user = relationship('User')


class Cart(Base):
    __tablename__ = 'carts'
    
    cart_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('Users.user_id'), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)
    
    user = relationship('User')
    cart_items = relationship('CartItem', back_populates='cart')


class CartItem(Base):
    __tablename__ = 'cart_items'
    
    cart_item_id = Column(Integer, primary_key=True, autoincrement=True)
    cart_id = Column(Integer, ForeignKey('carts.cart_id'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.product_id'), nullable=False)
    quantity = Column(Integer, nullable=False)
    
    cart = relationship('Cart', back_populates='cart_items')
    product = relationship('Product')


class UserView(Base):
    __tablename__ = 'user_views'

    view_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('Users.user_id'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.product_id'), nullable=False)
    view_timestamp = Column(DateTime, nullable=False)
    duration = Column(Integer, nullable=True)  # Duration in seconds if available

    user = relationship("User", back_populates="views")
    product = relationship("Product", back_populates="views")