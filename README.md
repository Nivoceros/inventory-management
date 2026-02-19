# Inventory Management System

A production-ready inventory management platform built with FastAPI (backend), MySQL (database), and Jinja2 templates (frontend).

## Features

- **User Authentication**: JWT-based secure login and registration
- **Role-Based Access Control**: Admin and User roles with permission enforcement
- **Inventory Management**: Full CRUD operations for products
- **Stock Management**: Track stock changes with complete audit logs
- **Dashboard**: Real-time inventory overview and management interface

## Tech Stack

- **Backend**: Python 3.8+, FastAPI, SQLAlchemy ORM
- **Database**: MySQL 5.7+
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Authentication**: JWT (JSON Web Tokens), bcrypt password hashing

## Project Structure

```
inventory-management/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI application entry point
│   │   ├── core/
│   │   │   ├── config.py           # Configuration and environment variables
│   │   │   ├── security.py         # Password hashing utilities
│   │   │   └── jwt.py              # JWT token handling
│   │   ├── database/
│   │   │   ├── connection.py       # SQLAlchemy engine and session
│   │   │   └── models.py           # ORM models (User, Product, StockLog)
│   │   ├── modules/
│   │   │   ├── auth/               # Authentication endpoints
│   │   │   ├── inventory/          # Product management endpoints
│   │   │   └── stock/              # Stock adjustment endpoints
│   │   ├── schemas/                # Pydantic request/response models
│   │   └── utils/                  # Helper functions
│   ├── requirements.txt            # Python dependencies
│   └── .env                        # Environment variables (create from template)
│
├── frontend/
│   ├── templates/                  # Jinja2 HTML templates
│   ├── static/
│   │   ├── css/                    # Stylesheets
│   │   └── js/                     # JavaScript files
│   └── index.html                  # Entry point
│
├── database/
│   └── schema.sql                  # Database schema and table definitions
│
└── README.md                       # This file
```

## Setup Instructions

### 1. Prerequisites

- Python 3.8 or higher
- MySQL 5.7 or higher (remote or local)
- pip (Python package manager)

### 2. Clone and Navigate

```bash
cd c:\Users\RMallanath\Downloads\inventory-management
```

### 3. Configure MySQL Database

#### Create Database and User

Connect to your MySQL server and run:

```sql
CREATE DATABASE inventory_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'inventory_user'@'%' IDENTIFIED BY 'your_secure_password';
GRANT ALL PRIVILEGES ON inventory_db.* TO 'inventory_user'@'%';
FLUSH PRIVILEGES;
```

#### Update .env File

Edit `backend/.env` with your MySQL connection details:

```env
DATABASE_URL=mysql+pymysql://inventory_user:your_secure_password@your_mysql_host:3306/inventory_db
SECRET_KEY=your-very-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DEBUG=False
```

### 4. Set Up Python Environment

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 5. Run Backend Server

```bash
# From backend directory (with venv activated)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: `http://localhost:8000`

### 6. Access Frontend

Open your browser and navigate to:

```
http://localhost:8000
```

You'll be redirected to the login page.

## Default Credentials

After running the database schema, create the first admin user:

- **Username**: admin
- **Email**: admin@inventory.local
- **Password**: (set during registration)
- **Role**: ADMIN

## API Endpoints

### Authentication

- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login and get JWT token

### Inventory Management

- `GET /api/inventory/products` - List all products
- `POST /api/inventory/products` - Create product (admin)
- `GET /api/inventory/products/{id}` - Get product details
- `PUT /api/inventory/products/{id}` - Update product (admin)
- `DELETE /api/inventory/products/{id}` - Delete product (admin)

### Stock Management

- `POST /api/stock/increase` - Increase stock (admin)
- `POST /api/stock/decrease` - Decrease stock (admin)
- `GET /api/stock/logs` - View stock change logs

## Development Notes

- **Database Migrations**: Tables are created automatically on first run
- **Password Hashing**: Uses bcrypt with salt rounds configured in `core/security.py`
- **JWT Tokens**: Tokens expire after 30 minutes (configurable via `.env`)
- **CORS**: Currently disabled for development; enable in `main.py` if needed
- **Logging**: Structured logging available; configure in `core/config.py`

## Troubleshooting

### Database Connection Error

```
sqlalchemy.exc.OperationalError: (pymysql.err.OperationalError)
```

- Verify MySQL is running
- Check DATABASE_URL in `.env` with correct host, user, password
- Ensure `inventory_db` database exists
- Verify user has GRANT privileges

### JWT Token Invalid

- Ensure SECRET_KEY in `.env` is set correctly
- Check token has not expired (default: 30 mins)
- Verify Authorization header format: `Authorization: Bearer <token>`

### Module Not Found

```
ModuleNotFoundError: No module named 'fastapi'
```

- Ensure virtual environment is activated
- Run `pip install -r requirements.txt`

## Production Deployment

For production deployment:

1. Set `DEBUG=False` in `.env`
2. Use a production ASGI server (e.g., Gunicorn with Uvicorn workers)
3. Enable HTTPS/SSL
4. Use strong SECRET_KEY
5. Configure CORS for your frontend domain
6. Set up database backups
7. Use environment-specific secrets management

## License

MIT License - See LICENSE file for details

## Support

For issues or questions, check the troubleshooting section or open an issue.
