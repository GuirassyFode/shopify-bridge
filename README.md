# 🛍️ Shopify Bridge

[![CI/CD Pipeline](https://github.com/yourusername/shopify-bridge/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/yourusername/shopify-bridge/actions/workflows/ci-cd.yml)
[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code Style: Black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

A secure, production-ready Flask application for Shopify order voucher redemption via GraphQL API. Designed for enterprise-grade reliability with comprehensive error handling, input validation, and idempotent processing.

## ⚡ Quick Deploy

[![Deploy to Heroku](https://www.herokucdn.com/deploy/button.svg)](https://heroku.com/deploy?template=https://github.com/GuirassyFode/shopify-bridge/tree/main)

## 🚀 Features

- **Secure Voucher Redemption**: Redeem vouchers against Shopify orders with CSRF protection and input validation
- **GraphQL Integration**: Direct integration with Shopify's GraphQL Admin API for reliable order lookups
- **Idempotent Processing**: Redis-backed idempotency keys prevent duplicate voucher claims
- **Modern UI**: Clean, responsive design with real-time validation and loading states
- **Comprehensive Logging**: Detailed logs for debugging and audit trails with timestamps
- **Error Handling**: Specific, user-friendly error messages for all failure scenarios
- **Retry Logic**: Automatic retries for transient Shopify API failures
- **Docker Ready**: Pre-configured Docker and docker-compose for easy deployment
- **CI/CD Pipeline**: GitHub Actions for automated testing, linting, and security checks

## 📋 Requirements

- Python 3.10+
- Redis 4.5+
- Shopify store with custom app access
- Shopify API v2025-10 or compatible version

## 🔧 Installation

### Local Development

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/shopify-bridge.git
cd shopify-bridge
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -e ".[dev]"
```

4. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your Shopify credentials and Redis URL
```

5. **Start Redis** (in another terminal)
```bash
# Docker approach (recommended)
docker run -d -p 6379:6379 redis:7-alpine

# Or install locally and run: redis-server
```

6. **Run the application**
```bash
python app.py
```

Visit `http://localhost:5001/redeem` to see the app in action.

### Docker Deployment

```bash
# Build and run with docker-compose
docker-compose up -d

# Or build manually
docker build -t shopify-bridge:latest .
docker run -p 5001:5001 --env-file .env shopify-bridge:latest
```

## 🔐 Environment Variables

Create a `.env` file based on `.env.example`:

| Variable | Description | Example |
|----------|-------------|---------|
| `FLASK_ENV` | Flask environment | `production` or `development` |
| `SECRET_KEY` | Session encryption key (min 32 chars) | `your-secret-key-here` |
| `SHOPIFY_API_URL` | Shopify GraphQL endpoint | `https://store.myshopify.com/admin/api/2025-10/graphql.json` |
| `SHOPIFY_ACCESS_TOKEN` | Shopify API access token | `shpat_xxxx` |
| `IDEMPOTENCY_REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `REQUEST_TIMEOUT_SECONDS` | API request timeout | `10` |

### Generating a Strong Secret Key

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

## 📚 Usage

### Web UI

1. Navigate to `http://your-server:5001/redeem`
2. Enter your **Order GID** (format: `gid://shopify/Order/123456789`)
3. Enter your **Voucher Code** (3-50 alphanumeric characters)
4. Click **Redeem Voucher**

### API Usage (cURL)

```bash
# Fetch CSRF token
csrf=$(curl -s -c cookies.txt http://localhost:5001/redeem \
  | sed -n 's/.*name="csrf_token" value="\([^"]*\)".*/\1/p')

# Submit redemption
curl -b cookies.txt -X POST http://localhost:5001/redeem \
  -F "order_gid=gid://shopify/Order/7018781507888" \
  -F "voucher_code=TEST123" \
  -F "csrf_token=$csrf"
```

### Response Codes

| Code | Status | Description |
|------|--------|-------------|
| `200` | Success | Voucher redeemed successfully |
| `400` | Bad Request | Invalid input or order doesn't meet minimum total |
| `404` | Not Found | Order not found in Shopify |
| `409` | Conflict | Voucher already redeemed (idempotency) |
| `502` | Server Error | Shopify API error or network failure |

## 🔍 Finding Your Shopify Order GID

### Method 1: Shopify Admin UI
1. Go to Shopify Admin → Orders
2. Click the order
3. Look for the **GraphQL Admin API** section
4. Copy the **ID** (format: `gid://shopify/Order/...`)

### Method 2: REST API
```bash
curl -H "X-Shopify-Access-Token: $SHOPIFY_ACCESS_TOKEN" \
  "https://your-store.myshopify.com/admin/api/2025-10/orders.json?status=any" \
  | jq '.orders[0].admin_graphql_api_id'
```

### Method 3: Create Test Order with Script
```bash
python create_test_order.py
# Returns: Order GID: gid://shopify/Order/7018781507888
```
![alt text](<Screenshot 2025-12-08 at 8.02.33 AM.png>)
## 🧪 Testing

### Run all tests with coverage
```bash
pytest tests/ -v --cov=. --cov-report=html
```

### Run specific test
```bash
pytest tests/test_app.py::test_redeem_success -v
```

### Run linting checks
```bash
black --check .
flake8 .
pylint **/*.py
```

## 🔒 Security Considerations

- **CSRF Protection**: All POST requests require valid CSRF tokens
- **Input Validation**: Strict regex patterns and length limits on all inputs
- **SQL Injection Prevention**: Uses parameterized GraphQL queries
- **XSS Prevention**: Jinja2 template auto-escaping enabled
- **Rate Limiting**: Implement with reverse proxy (nginx, Cloudflare)
- **HTTPS Only**: Always use HTTPS in production
- **Secret Management**: Use environment variables, never hardcode secrets

### Recommended Production Setup

1. **Use HTTPS**
```bash
# With nginx reverse proxy
upstream shopify_bridge {
    server localhost:5001;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    location / {
        proxy_pass http://shopify_bridge;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_set_header X-Forwarded-Proto https;
    }
}
```

2. **Enable Rate Limiting** (nginx)
```nginx
limit_req_zone $binary_remote_addr zone=redeem:10m rate=5r/m;
location /redeem {
    limit_req zone=redeem burst=10;
    proxy_pass http://shopify_bridge;
}
```

3. **Use Secrets Manager**
```bash
# With Docker Secrets (Swarm) or Kubernetes
docker run --secret shopify_token shopify-bridge:latest
```

4. **Monitor & Alert**
- Set up application logging to centralized service (ELK, Datadog)
- Monitor Redis health and connection pool
- Alert on failed Shopify API requests

## 🚀 Deployment

### Heroku (Recommended for Quick Start)

#### Option 1: One-Click Deploy (Easiest)
Click the button below to deploy directly to Heroku:

[![Deploy to Heroku](https://www.herokucdn.com/deploy/button.svg)](https://heroku.com/deploy?template=https://github.com/GuirassyFode/shopify-bridge/tree/main)

#### Option 2: Manual Deployment via CLI

**Prerequisites:**
- Heroku account (free tier works for testing)
- Heroku CLI installed (`brew install heroku` on macOS)
- Git repository initialized

**Steps:**

1. **Login to Heroku**
```bash
heroku login
```

2. **Create Heroku app**
```bash
heroku create your-app-name
# Or let Heroku auto-generate: heroku create
```

3. **Add Redis add-on**
```bash
heroku addons:create heroku-redis:premium-0 --app your-app-name
# Note: Premium-0 is $15/month; use hobby-dev ($0) for testing
heroku addons:create heroku-redis:hobby-dev --app your-app-name
```

4. **Set environment variables**
```bash
heroku config:set FLASK_ENV=production --app your-app-name
heroku config:set SECRET_KEY=$(python -c "import secrets; print(secrets.token_urlsafe(32))") --app your-app-name
heroku config:set SHOPIFY_API_URL="https://yourstore.myshopify.com/admin/api/2024-10/graphql.json" --app your-app-name
heroku config:set SHOPIFY_ACCESS_TOKEN="shpat_your_token_here" --app your-app-name
heroku config:set REQUEST_TIMEOUT_SECONDS=10 --app your-app-name
```

5. **Push to Heroku**
```bash
git remote add heroku https://git.heroku.com/your-app-name.git
git push heroku main
```

6. **Verify deployment**
```bash
heroku logs --tail --app your-app-name
# Should show "Application running on http://..."
```

7. **Open your app**
```bash
heroku open --app your-app-name
# Or visit: https://your-app-name.herokuapp.com/redeem
```

**Scaling:**
```bash
# View current dyno size
heroku ps --app your-app-name

# Scale to 2 web dynos
heroku ps:scale web=2 --app your-app-name

# View costs
heroku billing --app your-app-name
```

**Troubleshooting:**
```bash
# View logs
heroku logs -n 100 --app your-app-name

# Check Redis connection
heroku redis:info --app your-app-name

# Restart app
heroku restart --app your-app-name

# Rollback to previous version
heroku releases --app your-app-name
heroku releases:rollback v2 --app your-app-name
```

### AWS ECS/Fargate
```bash
# Build and push to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account>.dkr.ecr.us-east-1.amazonaws.com
docker tag shopify-bridge:latest <account>.dkr.ecr.us-east-1.amazonaws.com/shopify-bridge:latest
docker push <account>.dkr.ecr.us-east-1.amazonaws.com/shopify-bridge:latest
```

### Kubernetes
```bash
# Create deployment
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
```

### DigitalOcean App Platform
```bash
# Connect GitHub repository and enable auto-deploy
# Set environment variables in dashboard
```

## 📊 Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   Web Client (Browser)                   │
└────────────────────────────┬────────────────────────────┘
                             │ HTTP/HTTPS
                             ▼
┌─────────────────────────────────────────────────────────┐
│              Flask Application (Port 5001)               │
│  ┌─────────────────────────────────────────────────────┐ │
│  │  CSRF Protection │ Input Validation │ Session Mgmt  │ │
│  └─────────────────────────────────────────────────────┘ │
│  ┌─────────────────────────────────────────────────────┐ │
│  │  Idempotency Key Check (Redis)                      │ │
│  └─────────────────────────────────────────────────────┘ │
│  ┌─────────────────────────────────────────────────────┐ │
│  │  GraphQL Request to Shopify API (with Retry Logic)  │ │
│  └─────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
         │                              │
         ▼                              ▼
    ┌─────────────┐              ┌──────────────────┐
    │    Redis    │              │  Shopify API     │
    │  (Port 6379)│              │  (GraphQL)       │
    └─────────────┘              └──────────────────┘
```

## 📝 API Reference

### GET /redeem
Display the voucher redemption form.

**Response**: HTML form page with CSRF token

### POST /redeem
Submit voucher redemption request.

**Parameters**:
- `order_gid` (string, required): Shopify order GraphQL ID
- `voucher_code` (string, required): Voucher code (3-50 chars)
- `csrf_token` (string, required): CSRF token from form

**Success Response** (200):
```json
{
  "success": true,
  "message": "✓ Voucher redeemed successfully!",
  "order": {
    "id": "gid://shopify/Order/123456789",
    "name": "#1001",
    "total_price": "50.00",
    "currency": "USD",
    "customer": {"email": "customer@example.com"}
  }
}
```

**Error Response** (4xx/5xx):
```json
{
  "success": false,
  "message": "Specific error description",
  "error_code": "INVALID_GID_FORMAT"
}
```

## 🐛 Troubleshooting

### "The session is unavailable because no secret key was set"
**Solution**: Ensure `SECRET_KEY` is set in `.env` with a non-empty value
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))" >> .env
```

### "Unable to fetch order from Shopify"
**Solution**: Verify Shopify credentials and GID format
```bash
# Check token is valid
curl -H "X-Shopify-Access-Token: $SHOPIFY_ACCESS_TOKEN" \
  "https://your-store.myshopify.com/admin/api/2025-10/oauth/access_scopes.json" | jq
```

### "Order not found"
**Solution**: Verify order exists in Shopify Admin and GID is correct
```bash
# List all orders
curl -H "X-Shopify-Access-Token: $SHOPIFY_ACCESS_TOKEN" \
  "https://your-store.myshopify.com/admin/api/2025-10/orders.json?status=any" | jq '.orders[0].admin_graphql_api_id'
```

### "Voucher already processed or in progress"
**Solution**: This is the idempotency protection working. To retry:
```bash
# Clear Redis entry (use with caution!)
redis-cli DEL "redeem:anonymous:gid://shopify/Order/123456789:TEST123"
```

### Redis connection refused
**Solution**: Ensure Redis is running
```bash
# Check Redis is running
redis-cli ping  # Should return: PONG

# If not running:
redis-server  # Or: docker run -d -p 6379:6379 redis:7-alpine
```

## 📈 Performance Tuning

### Optimize Gunicorn Workers
```bash
# For N CPU cores: workers = (2 × N) + 1
gunicorn --workers 9 --worker-class sync app:app
```

### Redis Connection Pooling
Already configured in `redis.from_url()` with default pool settings.

### Enable Caching
```python
# In app.py
@app.after_request
def add_cache_headers(response):
    if request.endpoint == 'redeem':
        response.cache_control.max_age = 0  # No cache for forms
    return response
```

## 📚 Additional Resources

- [Shopify GraphQL Admin API Docs](https://shopify.dev/api/admin-graphql)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Redis Documentation](https://redis.io/documentation)
- [OWASP Security Best Practices](https://owasp.org/www-project-web-security-testing-guide/)

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Shopify for their excellent GraphQL API
- Flask team for the lightweight framework
- Redis community for reliable data store
- All contributors and maintainers

## 📞 Support

For issues, questions, or suggestions:
- Open an [Issue](https://github.com/yourusername/shopify-bridge/issues)
- Check [Troubleshooting](#-troubleshooting) section
- Email: support@example.com

---

**Made with ❤️ for e-commerce developers**
