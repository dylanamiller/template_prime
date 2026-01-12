# Full-Stack Web Application Template

A professional, production-ready template for building modern SaaS applications with Python/FastAPI backend and React frontend.

## 🚀 Features

- **🔐 Authentication**: JWT-based auth with password hashing and token refresh
- **💳 Payments**: Complete Stripe integration with subscriptions and one-time payments
- **📊 Dashboard**: Professional user dashboard with sidebar navigation
- **🎨 Modern UI**: Clean, responsive design with Tailwind CSS
- **⚡ Fast Development**: Hot reload, TypeScript support, and modern tooling
- **🛡️ Security**: Rate limiting, CORS, security headers, and input validation
- **📱 Responsive**: Mobile-first design that works on all devices

## 🏗️ Architecture

### Backend (FastAPI + SQLAlchemy)
- **FastAPI**: Modern, fast web framework with automatic API documentation
- **SQLAlchemy**: Powerful ORM with migration support via Alembic
- **JWT Authentication**: Secure token-based authentication with refresh tokens
- **Stripe Integration**: Subscriptions, one-time payments, and webhook handling
- **Security**: Rate limiting, CORS, security headers, and request validation
- **Database**: SQLite for development (easily upgradeable to PostgreSQL/MySQL)

### Frontend (React + Vite)
- **React 18**: Modern React with hooks and context
- **Vite**: Lightning-fast build tool and development server
- **React Router**: Client-side routing with protected routes
- **Tailwind CSS**: Utility-first CSS framework
- **Stripe Elements**: Secure, PCI-compliant payment forms
- **Axios**: HTTP client with automatic token refresh

## 📁 Project Structure

```
template/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # API endpoints
│   │   ├── core/            # Configuration and utilities
│   │   ├── crud/            # Database operations
│   │   ├── middleware/      # Security and auth middleware
│   │   ├── models/          # Database models
│   │   ├── schemas/         # Pydantic schemas
│   │   └── main.py          # FastAPI application
│   ├── pyproject.toml       # Python dependencies and config
│   ├── .env.example         # Environment variables template
│   └── create_dev_data.py   # Development data seeding
├── frontend/
│   ├── src/
│   │   ├── components/      # Reusable React components
│   │   ├── context/         # React context providers
│   │   ├── pages/           # Page components
│   │   ├── services/        # API and external services
│   │   └── utils/           # Utility functions
│   ├── package.json         # Node.js dependencies
│   ├── tailwind.config.js   # Tailwind CSS configuration
│   └── .env.example         # Environment variables template
└── README.md
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Node.js 18+
- Git

### 1. Clone and Setup

```bash
git clone <your-repo-url> my-app
cd my-app
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e .[dev]

# Setup environment
cp .env.example .env
# Edit .env with your configuration (see Environment Variables section)

# Create development data
python create_dev_data.py

# Start the server
uvicorn app.main:app --reload
```

The backend will be available at http://localhost:8000

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Setup environment
cp .env.example .env
# Edit .env with your configuration

# Start development server
npm run dev
```

The frontend will be available at http://localhost:5173

## ⚙️ Environment Variables

### Backend (.env)

```bash
# Database
DATABASE_URL=sqlite:///./app.db

# Security
SECRET_KEY=your-secret-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Stripe (Get these from your Stripe dashboard)
STRIPE_SECRET_KEY=sk_test_your_stripe_secret_key_here
STRIPE_PUBLISHABLE_KEY=pk_test_your_stripe_publishable_key_here
STRIPE_WEBHOOK_SECRET=whsec_your_webhook_secret_here

# Development
DEBUG=true
DEVELOPMENT_MODE=true

# CORS
FRONTEND_URL=http://localhost:5173
```

### Frontend (.env)

```bash
# API Configuration
VITE_API_URL=http://localhost:8000

# Stripe
VITE_STRIPE_PUBLISHABLE_KEY=pk_test_your_stripe_publishable_key_here
```

## 🔧 Development

### Development Credentials

The template includes pre-configured development credentials:

- **Email**: dev@example.com
- **Password**: devpassword123

### Available Scripts

#### Backend
```bash
# Start development server
uvicorn app.main:app --reload

# Run tests
pytest

# Format code
black app/
isort app/

# Lint code
flake8 app/
```

#### Frontend
```bash
# Start development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Lint code
npm run lint
```

### API Documentation

When the backend is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🏪 Stripe Setup

1. **Create a Stripe Account**: Sign up at https://stripe.com

2. **Get API Keys**:
   - Go to Developers → API keys
   - Copy your publishable and secret keys
   - Add them to your environment files

3. **Create Products and Prices**:
   - Go to Products → Add product
   - Create pricing plans that match your subscription plans
   - Update the `stripe_price_id` and `stripe_product_id` in your database

4. **Setup Webhooks** (for production):
   - Go to Developers → Webhooks
   - Add endpoint: `https://yourdomain.com/api/v1/payments/webhook`
   - Select events: `invoice.payment_succeeded`, `invoice.payment_failed`, `customer.subscription.deleted`

## 🔒 Security Features

- **Rate Limiting**: Different limits for auth, payments, and general API endpoints
- **CORS**: Configurable cross-origin resource sharing
- **Security Headers**: CSP, HSTS, XSS protection, and more
- **Input Validation**: Request size limits and suspicious user agent blocking
- **Password Security**: Bcrypt hashing with salt
- **JWT Tokens**: Secure token-based authentication with refresh tokens

## 🚢 Deployment

### Backend Deployment

1. **Environment Setup**:
   ```bash
   # Use production database
   DATABASE_URL=postgresql://user:password@host:port/database
   
   # Generate secure secret key
   SECRET_KEY=$(python -c "import secrets; print(secrets.token_urlsafe(32))")
   
   # Disable debug mode
   DEBUG=false
   DEVELOPMENT_MODE=false
   ```

2. **Database Migration**:
   ```bash
   # Initialize Alembic (first time only)
   alembic init alembic
   
   # Create migration
   alembic revision --autogenerate -m "Initial migration"
   
   # Apply migration
   alembic upgrade head
   ```

3. **Run with Gunicorn**:
   ```bash
   pip install gunicorn
   gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

### Frontend Deployment

1. **Build for Production**:
   ```bash
   npm run build
   ```

2. **Serve Static Files**:
   - Upload the `dist/` folder to your hosting provider
   - Configure your web server to serve the files
   - Set up URL rewriting for single-page application routing

### Recommended Hosting

- **Backend**: Railway, Render, DigitalOcean App Platform
- **Frontend**: Vercel, Netlify, Cloudflare Pages
- **Database**: Neon, PlanetScale, Railway PostgreSQL

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm test
```

## 📚 Customization Guide

### Adding New Features

1. **Backend**:
   - Add models in `app/models/`
   - Create schemas in `app/schemas/`
   - Implement CRUD operations in `app/crud/`
   - Add API endpoints in `app/api/v1/`

2. **Frontend**:
   - Create components in `src/components/`
   - Add pages in `src/pages/`
   - Update routing in `src/App.jsx`

### Styling Customization

The template uses Tailwind CSS with custom components defined in `src/index.css`:
- `.btn-primary`, `.btn-secondary` - Button styles
- `.input-field` - Form input styles
- `.card` - Card component styles

### Database Changes

1. Update models in `app/models/`
2. Create migration: `alembic revision --autogenerate -m "Description"`
3. Apply migration: `alembic upgrade head`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes
4. Run tests: `pytest` (backend) and `npm test` (frontend)
5. Commit changes: `git commit -am 'Add feature'`
6. Push to branch: `git push origin feature-name`
7. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

- **Documentation**: Check this README and inline code comments
- **Issues**: Report bugs and request features via GitHub issues
- **Discussions**: Join discussions for questions and community support

## 🎯 Roadmap

- [ ] Add email notifications
- [ ] Implement team management
- [ ] Add file upload capabilities
- [ ] Create admin dashboard
- [ ] Add analytics and reporting
- [ ] Implement API versioning
- [ ] Add comprehensive test coverage
- [ ] Create Docker deployment setup

---

**Built with ❤️ for developers who want to ship fast.**