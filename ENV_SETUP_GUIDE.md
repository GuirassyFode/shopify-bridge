# 🔧 Environment Variables Setup Guide

This guide will help you configure your `.env` file to connect your application to Shopify.

---

## 📋 Required Environment Variables

Your `.env` file currently looks like this:

```env
FLASK_ENV=development
FLASK_DEBUG=1
SECRET_KEY=replace-with-secure-secret
SHOPIFY_API_URL=https://your-shop.myshopify.com/admin/api/2024-10/graphql.json
SHOPIFY_ACCESS_TOKEN=shpat_xxx_replace_me
IDEMPOTENCY_REDIS_URL=redis://localhost:6379/0
REQUEST_TIMEOUT_SECONDS=10
```

---

## 🔐 Step-by-Step Configuration

### 1. **SECRET_KEY** (Required for Production)

**Current:** `replace-with-secure-secret`

**For Development:** You can leave it as is for testing
**For Production:** Generate a strong secret key

**How to generate a strong secret:**
```bash
# Option 1: Using Python
python -c "import secrets; print(secrets.token_hex(32))"

# Option 2: Using OpenSSL
openssl rand -hex 32
```

**Example:**
```env
SECRET_KEY=a1b2c3d4e5f6789012345678901234567890abcdef1234567890abcdef123456
```

---

### 2. **SHOPIFY_API_URL** (Critical - Must be configured)

**Current:** `https://your-shop.myshopify.com/admin/api/2024-10/graphql.json`

**Format:** `https://[YOUR-STORE-NAME].myshopify.com/admin/api/[API-VERSION]/graphql.json`

**Steps to get your Shopify store URL:**

1. Log in to your Shopify admin panel
2. Look at the URL in your browser - it should be something like:
   - `https://admin.shopify.com/store/your-store-name`
   - Or `https://your-store-name.myshopify.com/admin`
3. Your store name is the part before `.myshopify.com`

**Example:**
```env
# If your store is "awesome-store.myshopify.com"
SHOPIFY_API_URL=https://awesome-store.myshopify.com/admin/api/2024-10/graphql.json
```

**API Version:** `2024-10` is current, but you can check Shopify's latest API version at:
https://shopify.dev/docs/api/admin-graphql

---

### 3. **SHOPIFY_ACCESS_TOKEN** (Critical - Must be configured)

**Current:** `shpat_xxx_replace_me`

**This is your Shopify Admin API access token**

#### 🎯 How to Create a Shopify Access Token:

**🏪 IMPORTANT: Use Your Store's Admin Page (NOT Shopify Partners)**

You need to use **your actual Shopify store's admin page**, not Shopify Partners:
- ✅ **Correct:** `https://your-store-name.myshopify.com/admin` or `https://admin.shopify.com/store/your-store-name`
- ❌ **Wrong:** `https://partners.shopify.com` (this is only for developers building apps for the App Store)

---

**Option A: Using a Custom App (Recommended for Your Own Store)**

1. **Go to your Shopify Store Admin:**
   - URL: `https://your-store-name.myshopify.com/admin`
   - Or: `https://admin.shopify.com/store/your-store-name`
   - Navigate to: `Settings` → `Apps and sales channels` → `Develop apps`

2. **Enable custom app development** (if not already enabled):
   - Click "Allow custom app development"

3. **Create a new app:**
   - Click "Create an app"
   - Name it something like "Voucher Redemption Bridge"
   - Click "Create app"

4. **Configure Admin API access:**
   - Click "Configure Admin API scopes"
   - Select the following scopes:
     - ✅ `read_orders` - To fetch order information
     - ✅ `write_orders` - To add notes to orders
   - Click "Save"

5. **Install the app:**
   - Click "Install app"
   - Confirm the installation

6. **Reveal and copy the access token:**
   - After installation, you'll see "Admin API access token"
   - Click "Reveal token once"
   - **⚠️ COPY THIS TOKEN NOW** - You won't be able to see it again!
   - It starts with `shpat_`

**Example:**
```env
SHOPIFY_ACCESS_TOKEN=shpat_your_actual_token_here_do_not_commit
```
⚠️ **IMPORTANT**: Never commit real access tokens to git. Use `.env` (which is in `.gitignore`) or GitHub Secrets.

---

**Option B: Using Shopify Partners (For Production Apps)**

1. Go to https://partners.shopify.com/
2. Create a partner account if you don't have one
3. Create a new app
4. Follow Shopify's OAuth flow to get access tokens

---

### 4. **Other Variables** (Already Configured)

These are already set correctly:

```env
FLASK_ENV=development        # Keep as "development" for testing
FLASK_DEBUG=1                # Enable debug mode (set to 0 for production)
IDEMPOTENCY_REDIS_URL=redis://localhost:6379/0  # Redis is now running
REQUEST_TIMEOUT_SECONDS=10   # Timeout for API requests
```

---

## ✅ Final .env Example

Once configured, your `.env` should look like:

```env
FLASK_ENV=development
FLASK_DEBUG=1
SECRET_KEY=your-generated-secret-key-here
SHOPIFY_API_URL=https://your-actual-store.myshopify.com/admin/api/2024-10/graphql.json
SHOPIFY_ACCESS_TOKEN=shpat_your_actual_token_here
IDEMPOTENCY_REDIS_URL=redis://localhost:6379/0
REQUEST_TIMEOUT_SECONDS=10
```

---

## 🧪 Testing Your Configuration

1. **Save your `.env` file** with the updated values

2. **Run the application:**
   ```bash
   python app.py
   ```

3. **If port 5000 is in use**, run on a different port:
   ```bash
   # Option 1: Disable AirPlay Receiver on macOS
   # System Settings > General > AirDrop & Handoff > AirPlay Receiver (turn off)
   
   # Option 2: Use a different port
   flask run --port 5001
   # Or edit app.py line 117: change port=5000 to port=5001
   ```

4. **Visit your application:**
   - http://localhost:5000 (or your chosen port)
   - Go to "Redeem Voucher"
   - Try entering a test Order GID

---

## 🔍 How to Get a Test Order GID

To test the application, you need a real Order GID from your Shopify store:

1. **Go to your Shopify Admin**
2. **Navigate to:** Orders
3. **Click on any order**
4. **Look at the URL**, it will be something like:
   ```
   https://admin.shopify.com/store/your-store/orders/5678901234
   ```
   The number at the end is the numeric order ID

5. **Convert to GID format:**
   ```
   gid://shopify/Order/5678901234
   ```

6. **Test in your app:**
   - Order GID: `gid://shopify/Order/5678901234`
   - Voucher Code: `TEST123` (any alphanumeric code)

---

## ⚠️ Security Warnings

1. **NEVER commit your `.env` file to Git**
   - It's already in `.gitignore` - keep it that way!

2. **Keep your access token secret**
   - Don't share it in screenshots, logs, or public places

3. **For production:**
   - Use a strong SECRET_KEY
   - Set FLASK_DEBUG=0
   - Use environment variables instead of .env file
   - Consider using Shopify OAuth flow instead of access tokens

---

## 🐛 Troubleshooting

### Error: "Missing required environment variables"
- Make sure you've replaced `your-shop` and `shpat_xxx_replace_me` with real values

### Error: "Failed to connect to Redis"
- Redis should be running. Check with: `redis-cli ping`
- Should return: `PONG`

### Error: "Port 5000 is in use"
- Disable AirPlay Receiver on macOS, or
- Use a different port (see testing section above)

### Error: "Unable to fetch order from Shopify"
- Check your `SHOPIFY_API_URL` is correct
- Verify your `SHOPIFY_ACCESS_TOKEN` is valid
- Make sure the order GID exists in your store
- Check the custom app has `read_orders` scope enabled

---

## 📚 Additional Resources

- **Shopify Admin API Documentation:** https://shopify.dev/docs/api/admin-graphql
- **Custom Apps Guide:** https://help.shopify.com/en/manual/apps/custom-apps
- **API Scopes Reference:** https://shopify.dev/docs/api/usage/access-scopes

---

**Last Updated:** December 5, 2025
