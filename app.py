# app.py
import os
import sys
from flask import Flask, render_template, request, session, redirect, url_for
from flask_wtf.csrf import CSRFProtect
from dotenv import load_dotenv
import redis
import logging
from shopify_interface import get_order_by_gid, add_order_note, list_orders
from domain_objs import Order
from datetime import timedelta

load_dotenv()  # loads .env in dev

# Validate required environment variables
REQUIRED_ENV_VARS = ["SHOPIFY_API_URL", "SHOPIFY_ACCESS_TOKEN"]
missing_vars = [var for var in REQUIRED_ENV_VARS if not os.getenv(var)]
if missing_vars:
    raise RuntimeError(f"Missing required environment variables: {', '.join(missing_vars)}")

SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")
IDEMPOTENCY_REDIS_URL = os.getenv("IDEMPOTENCY_REDIS_URL", "redis://localhost:6379/0")

app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = SECRET_KEY
app.permanent_session_lifetime = timedelta(hours=8)

# Enable CSRF protection
csrf = CSRFProtect(app)

# Configure logging
logger = logging.getLogger("shopify_bridge_app")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
logger.addHandler(handler)

# Setup Redis with error handling
try:
    redis_client = redis.from_url(IDEMPOTENCY_REDIS_URL, decode_responses=True)
    redis_client.ping()
    logger.info("Redis connection successful")
except Exception as e:
    logger.error(f"Redis connection failed: {e}")
    # For production, you might want to fail fast or use a fallback
    raise RuntimeError(f"Failed to connect to Redis: {e}")

def idempotency_key(user_id: str, order_gid: str, voucher_code: str) -> str:
    return f"redeem:{user_id}:{order_gid}:{voucher_code}"

@app.route("/")
def index():
    try:
        orders = list_orders(limit=25)
    except Exception as e:
        logger.exception(f"Failed to list orders for index: {e}")
        orders = []
    return render_template("order_list.html", orders=orders)


@app.route("/orders")
def orders_view():
    try:
        orders = list_orders(limit=50)
    except Exception as e:
        logger.exception(f"Failed to list orders: {e}")
        return render_template("order_list.html", orders=[], error="Unable to fetch orders from Shopify"), 502
    return render_template("order_list.html", orders=orders)

@app.route("/redeem", methods=["GET", "POST"])
def redeem():
    # NOTE: in production you must authenticate & verify the user can access the order
    if request.method == "GET":
        return render_template("redeem.html", success=None, message=None, order=None, error_code=None)

    # POST flow
    # Make session permanent for better UX
    session.permanent = True
    user_id = session.get("user_id", "anonymous")  # replace with real auth
    order_gid = request.form.get("order_gid", "").strip()
    voucher_code = request.form.get("voucher_code", "").strip()

    # Enhanced input validation with helpful error messages
    if not order_gid or not voucher_code:
        logger.warning(f"Missing fields: order_gid={bool(order_gid)}, voucher_code={bool(voucher_code)}")
        return render_template("redeem.html", success=False, message="Please enter both Order GID and Voucher Code", order=None, error_code="MISSING_FIELDS"), 400
    
    # Validate GID format
    if not order_gid.startswith("gid://shopify/Order/"):
        logger.warning(f"Invalid GID format: {order_gid[:50]}")
        return render_template("redeem.html", success=False, message="Invalid Order GID. Must start with 'gid://shopify/Order/'", order=None, error_code="INVALID_GID_FORMAT"), 400
    
    # Validate GID has numeric part
    try:
        gid_parts = order_gid.split("/")
        if len(gid_parts) < 5 or not gid_parts[4].isdigit():
            raise ValueError("Invalid GID structure")
    except (ValueError, IndexError):
        logger.warning(f"GID parse error: {order_gid}")
        return render_template("redeem.html", success=False, message="Order GID must contain a valid numeric order ID", order=None, error_code="INVALID_GID_STRUCTURE"), 400
    
    # Validate voucher code length and characters
    if len(voucher_code) < 3:
        logger.warning(f"Voucher code too short: {len(voucher_code)} chars")
        return render_template("redeem.html", success=False, message="Voucher code must be at least 3 characters", order=None, error_code="VOUCHER_TOO_SHORT"), 400
    if len(voucher_code) > 50:
        logger.warning(f"Voucher code too long: {len(voucher_code)} chars")
        return render_template("redeem.html", success=False, message="Voucher code must be at most 50 characters", order=None, error_code="VOUCHER_TOO_LONG"), 400
    
    # Basic sanitization - only allow alphanumeric and common special characters
    import re
    if not re.match(r'^[a-zA-Z0-9\-_]+$', voucher_code):
        logger.warning(f"Voucher code invalid chars: {voucher_code}")
        return render_template("redeem.html", success=False, message="Voucher code can only contain letters, numbers, hyphens, and underscores", order=None, error_code="INVALID_VOUCHER_CHARS"), 400

    key = idempotency_key(user_id, order_gid, voucher_code)
    # atomic claim: set if not exists
    claimed = redis_client.setnx(key, "processing")
    if not claimed:
        logger.info(f"Duplicate redeem attempt: {key}")
        return render_template("redeem.html", success=False, message="This voucher has already been redeemed or is being processed. Please try a different code.", order=None, error_code="DUPLICATE_REDEEM"), 409
    # set TTL for safety
    redis_client.expire(key, 24 * 3600)

    try:
        logger.info(f"Fetching order: {order_gid}")
        order = get_order_by_gid(order_gid)
    except Exception as e:
        logger.exception(f"Failed to fetch order {order_gid}: {e}")
        redis_client.delete(key)
        return render_template("redeem.html", success=False, message="Unable to fetch order from Shopify. Check the Order GID and try again.", order=None, error_code="FETCH_ORDER_FAILED"), 502

    if not order:
        logger.warning(f"Order not found: {order_gid}")
        redis_client.delete(key)
        return render_template("redeem.html", success=False, message="Order not found in Shopify. Please verify the Order GID is correct.", order=None, error_code="ORDER_NOT_FOUND"), 404

    # Business rule: example minimum total (customize)
    min_total = 10.00
    if float(order.total_price) < min_total:
        logger.warning(f"Order total {order.total_price} less than minimum {min_total}")
        redis_client.delete(key)
        return render_template("redeem.html", success=False, message=f"Order total (${order.total_price}) must be at least ${min_total}", order=order.__dict__, error_code="ORDER_TOO_SMALL"), 400

    # Attempt redemption: we record a note on the order as simple demo
    try:
        note = f"Voucher '{voucher_code}' redeemed by user '{user_id}' on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        logger.info(f"Adding order note to {order.id}: {note}")
        ok = add_order_note(order.id, note)
        if ok:
            # mark success
            redis_client.setex(key, 24 * 3600, "1")
            logger.info(f"Voucher redeemed successfully: {order_gid} / {voucher_code}")
            return render_template("redeem.html", success=True, message="✓ Voucher redeemed successfully!", order=order.__dict__, error_code=None)
        else:
            logger.error(f"add_order_note returned False for {order.id}")
            redis_client.delete(key)
            return render_template("redeem.html", success=False, message="Redemption failed. Please try again.", order=order.__dict__, error_code="REDEMPTION_FAILED"), 500
    except Exception as e:
        logger.exception(f"Redemption mutation failed: {e}")
        redis_client.delete(key)
        return render_template("redeem.html", success=False, message="Redemption failed due to a server error. Please try again.", order=order.__dict__, error_code="REDEMPTION_ERROR"), 502

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=os.getenv("FLASK_ENV") == "development")
