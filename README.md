# FastAPI E-commerce Backend

A comprehensive, production-ready e-commerce backend API built with FastAPI, featuring user authentication, product management, shopping cart, orders, payments, reviews, wishlists, and more.

## Features

- **User Authentication & Authorization**: JWT-based authentication with role-based access control
- **Product Management**: CRUD operations for products with categories, brands, attributes, and images
- **Shopping Cart**: Add, update, and remove items from cart
- **Order Management**: Complete order processing workflow
- **Payment Integration**: Payment processing support
- **Product Reviews & Ratings**: Customer reviews and ratings system
- **Wishlist**: Save favorite products
- **Product Discounts & Coupons**: Discount management system
- **Product Recommendations**: Smart product recommendation engine
- **User Search Queries**: Track and analyze user search behavior
- **User Addresses**: Multiple address management
- **File Uploads**: Product image upload and management
- **CORS Support**: Configurable cross-origin resource sharing

## Tech Stack

- **Framework**: FastAPI
- **Database**: MySQL with async support (aiomysql)
- **ORM**: SQLAlchemy (async)
- **Authentication**: JWT (PyJWT, python-jose)
- **Password Hashing**: Passlib with bcrypt
- **Server**: Uvicorn
- **File Uploads**: python-multipart

## Project Structure

```
fastApi-Ecommerce-Backend/
├── app/
│   ├── __init__.py
│   ├── main.py                    # Application entry point
│   ├── authentication/            # Authentication logic
│   │   ├── __init__.py
│   │   ├── authentication.py      # JWT auth, password hashing
│   │   └── login.py               # Login endpoints
│   ├── database/                  # Database configuration
│   │   ├── __init__.py
│   │   ├── database.py            # Database connection
│   │   ├── model.py               # SQLAlchemy models
│   │   └── schema.py              # Pydantic schemas
│   ├── router/                    # API routes
│   │   ├── user.py
│   │   ├── product.py
│   │   ├── cart.py
│   │   ├── order.py
│   │   ├── payment.py
│   │   ├── review.py
│   │   ├── wishlist.py
│   │   ├── category.py
│   │   ├── inventory.py
│   │   └── ... (more routers)
│   └── justfunction/              # Utility functions
│       └── commonfunction.py
├── uploaded_images/               # Product images storage
├── output/                        # Static files
├── requirements.txt               # Python dependencies
├── render.yaml                    # Render deployment config
├── .env.example                   # Environment variables template
├── .gitignore
└── README.md

```

## Installation & Setup

### Local Development

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd fastApi-Ecommerce-Backend
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and configure your settings:
   ```env
   DATABASE_URL=mysql+aiomysql://username:password@localhost:3306/ecommerce
   SECRET_KEY=your-super-secret-key-here
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3000
   ```

5. **Set up MySQL database**
   ```bash
   # Create a new database
   mysql -u root -p
   CREATE DATABASE ecommerce;
   EXIT;
   ```

6. **Run the application**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

7. **Access the API**
   - API: http://localhost:8000
   - Interactive Docs (Swagger): http://localhost:8000/docs
   - Alternative Docs (ReDoc): http://localhost:8000/redoc

## Deployment to Render

### Prerequisites
- GitHub account
- Render account (free tier available)
- MySQL database (can be created on Render or use external provider)

### Step-by-Step Deployment Guide

#### Option 1: Using render.yaml (Recommended)

1. **Push your code to GitHub**
   ```bash
   git add .
   git commit -m "Prepare for Render deployment"
   git push origin main
   ```

2. **Create a MySQL Database on Render**
   - Go to [Render Dashboard](https://dashboard.render.com/)
   - Click "New +" and select "MySQL"
   - Choose a name (e.g., `ecommerce-mysql-db`)
   - Select the Free plan
   - Click "Create Database"
   - **Save the Internal Database URL** - you'll need this later

3. **Deploy the Web Service**
   - In Render Dashboard, click "New +" and select "Blueprint"
   - Connect your GitHub repository
   - Render will automatically detect the `render.yaml` file
   - Click "Apply"

4. **Configure Environment Variables**
   After the service is created, go to the service's "Environment" tab and set:

   ```
   DATABASE_URL=<your-render-mysql-internal-url>
   SECRET_KEY=<generate-a-secure-random-key>
   ALLOWED_ORIGINS=https://your-frontend-domain.com,http://localhost:5173
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   ```

   To generate a secure SECRET_KEY:
   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

5. **Deploy**
   - Render will automatically build and deploy your application
   - Wait for the build to complete
   - Your API will be available at: `https://your-service-name.onrender.com`

#### Option 2: Manual Deployment

1. **Push code to GitHub**
   ```bash
   git add .
   git commit -m "Prepare for Render deployment"
   git push origin main
   ```

2. **Create MySQL Database on Render**
   - Follow step 2 from Option 1 above

3. **Create Web Service**
   - Go to Render Dashboard
   - Click "New +" and select "Web Service"
   - Connect your GitHub repository
   - Configure the service:
     - **Name**: `fastapi-ecommerce-backend`
     - **Region**: Choose closest to your users
     - **Branch**: `main`
     - **Runtime**: `Python 3`
     - **Build Command**: `pip install -r requirements.txt`
     - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
     - **Plan**: Free

4. **Add Environment Variables**
   - Click "Advanced" and add environment variables:
     ```
     DATABASE_URL=<your-render-mysql-internal-url>
     SECRET_KEY=<generate-a-secure-random-key>
     ALLOWED_ORIGINS=https://your-frontend-domain.com
     ACCESS_TOKEN_EXPIRE_MINUTES=30
     ```

5. **Create and Deploy**
   - Click "Create Web Service"
   - Render will build and deploy your application

### Post-Deployment

1. **Test your API**
   ```bash
   curl https://your-service-name.onrender.com/docs
   ```

2. **Update Frontend Configuration**
   Update your frontend application to use the new API URL:
   ```javascript
   const API_URL = "https://your-service-name.onrender.com";
   ```

3. **Update CORS Settings**
   Make sure to add your frontend domain to the `ALLOWED_ORIGINS` environment variable in Render.

### Important Notes

- **Free Tier Limitations**:
  - Services on the free tier spin down after 15 minutes of inactivity
  - First request after spin-down may take 30-60 seconds
  - 750 hours/month of runtime

- **Database Persistence**:
  - The MySQL database on Render's free tier has limited storage
  - Consider upgrading for production use

- **File Storage**:
  - Uploaded images are stored on the server's filesystem
  - For production, consider using cloud storage (AWS S3, Cloudinary, etc.)
  - Files on Render's free tier are ephemeral and will be lost on redeploy

- **Environment Variables**:
  - Never commit `.env` file to Git
  - Always use environment variables for sensitive data
  - Update `ALLOWED_ORIGINS` with your actual frontend URL

## API Documentation

Once deployed, access the interactive API documentation:
- Swagger UI: `https://your-service-name.onrender.com/docs`
- ReDoc: `https://your-service-name.onrender.com/redoc`

### Key Endpoints

#### Authentication
- `POST /login` - User login
- `POST /register` - User registration

#### Products
- `GET /products/` - List all products (with filters)
- `GET /products/{id}` - Get product details
- `POST /products/` - Create product (with image upload)
- `PUT /products/{id}` - Update product
- `DELETE /products/{id}` - Delete product
- `GET /products/searchedproducts/` - Search products

#### Cart
- `GET /cart/` - Get user's cart
- `POST /cart/` - Add item to cart
- `PUT /cart/{id}` - Update cart item
- `DELETE /cart/{id}` - Remove from cart

#### Orders
- `GET /orders/` - List user orders
- `POST /orders/` - Create order
- `GET /orders/{id}` - Get order details

#### Reviews
- `GET /reviews/` - List reviews
- `POST /reviews/` - Create review
- `PUT /reviews/{id}` - Update review
- `DELETE /reviews/{id}` - Delete review

## Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `DATABASE_URL` | MySQL database connection string | - | Yes |
| `SECRET_KEY` | JWT secret key for token generation | - | Yes |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiration time in minutes | 30 | No |
| `ALLOWED_ORIGINS` | Comma-separated list of allowed CORS origins | localhost | Yes |
| `PORT` | Server port (set automatically by Render) | 8000 | No |

## Database Schema

The application uses the following main tables:
- `Users` - User accounts
- `roles` - User roles
- `user_roles` - User-role mapping
- `categories` - Product categories (hierarchical)
- `brand` - Product brands
- `products` - Products
- `product_images` - Product images
- `product_attributes` - Product attributes
- `productdiscounts` - Product discounts
- `inventory` - Product inventory
- `carts` - Shopping carts
- `cart_items` - Cart items
- `orders` - Orders
- `order_items` - Order items
- `payments` - Payment records
- `reviews` - Product reviews
- `wishlist` - User wishlists
- `wishlist_items` - Wishlist items
- `coupons` - Discount coupons
- `user_addresses` - User addresses
- `user_search_queries` - Search analytics
- `user_views` - Product view tracking

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Verify `DATABASE_URL` is correct
   - Check database server is running
   - Ensure firewall allows connections

2. **CORS Error**
   - Add your frontend URL to `ALLOWED_ORIGINS`
   - Make sure the environment variable is set in Render

3. **File Upload Issues**
   - Check `uploaded_images` directory exists
   - Verify file permissions
   - For production, use cloud storage

4. **JWT Token Errors**
   - Verify `SECRET_KEY` is set
   - Check token hasn't expired
   - Ensure consistent `SECRET_KEY` across restarts

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License.

## Support

For issues and questions:
- Open an issue on GitHub
- Check the API documentation at `/docs`
- Review the troubleshooting section above

## Acknowledgments

- FastAPI framework
- SQLAlchemy ORM
- Render hosting platform