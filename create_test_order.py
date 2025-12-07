#!/usr/bin/env python3
"""
Script to create test orders in Shopify for testing the voucher redemption app.
"""

import os
import requests
from dotenv import load_dotenv
from datetime import datetime
from urllib.parse import urlparse

load_dotenv()

SHOPIFY_API_URL = os.getenv("SHOPIFY_API_URL")
SHOPIFY_ACCESS_TOKEN = os.getenv("SHOPIFY_ACCESS_TOKEN")

# REST API version to use for product/order operations
API_VERSION = "2025-10"

# Derive REST base URL from SHOPIFY_API_URL (which may be the GraphQL endpoint)
API_BASE = None
if SHOPIFY_API_URL:
  parsed = urlparse(SHOPIFY_API_URL)
  if parsed.netloc:
    API_BASE = f"{parsed.scheme}://{parsed.netloc}/admin/api/{API_VERSION}"

HEADERS = {
  "Content-Type": "application/json",
  "X-Shopify-Access-Token": SHOPIFY_ACCESS_TOKEN
}

REST_HEADERS = HEADERS.copy()

# GraphQL mutation to create a draft order
CREATE_DRAFT_ORDER_MUTATION = """
mutation createDraftOrder($input: DraftOrderInput!) {
  draftOrderCreate(input: $input) {
    draftOrder {
      id
      name
      totalPrice
      customer {
        email
      }
      lineItems(first: 10) {
        nodes {
          title
          quantity
        }
      }
    }
    userErrors {
      field
      message
    }
  }
}
"""

# GraphQL mutation to complete (finalize) a draft order
COMPLETE_DRAFT_ORDER_MUTATION = """
mutation draftOrderComplete($id: ID!) {
  draftOrderComplete(id: $id) {
    draftOrder {
      id
      order {
        id
        name
        totalPriceSet {
          presentmentMoney {
            amount
            currencyCode
          }
        }
      }
    }
    userErrors {
      field
      message
    }
  }
}
"""

def ensure_product(title="Test Product - Voucher Redemption", price="50.00"):
  """
  Ensure a product with the given title exists. Returns (product_id, variant_id).
  """
  if not API_BASE:
    raise RuntimeError("API base URL not configured or could not be derived from SHOPIFY_API_URL")

  # Try to find an existing product with the same title
  try:
    resp = requests.get(f"{API_BASE}/products.json?limit=250", headers=REST_HEADERS, timeout=10)
    resp.raise_for_status()
    products = resp.json().get("products", [])
    for p in products:
      if p.get("title") == title:
        variants = p.get("variants", [])
        if variants:
          return p.get("id"), variants[0].get("id")

    # Not found — create it
    payload = {
      "product": {
        "title": title,
        "body_html": "Test product created via API",
        "vendor": "TestVendor",
        "variants": [{"price": price, "inventory_management": "shopify", "inventory_policy": "continue", "sku": "TEST-SKU"}]
      }
    }
    create_resp = requests.post(f"{API_BASE}/products.json", headers=REST_HEADERS, json=payload, timeout=10)
    create_resp.raise_for_status()
    prod = create_resp.json().get("product", {})
    variant = prod.get("variants", [])[0]
    return prod.get("id"), variant.get("id")
  except requests.exceptions.RequestException as e:
    print(f"❌ Error ensuring product: {e}")
    return None, None


def create_test_order(customer_email="fodemlgva@gmail.com", amount=50.00):
    """
    Creates a test order in Shopify.
    
    Args:
        customer_email: Email for the test customer
        amount: Order total amount (must be >= 10.00 for your app)
    
    Returns:
        Order GID if successful, None otherwise
    """
    
    print(f"Ensuring product and creating order for {customer_email} with amount ${amount}...")
    try:
      product_id, variant_id = ensure_product()
      if not variant_id:
        print("❌ Could not create or find a product variant to order")
        return None

      # Create order via REST orders endpoint
      order_payload = {
        "order": {
          "line_items": [
            {"variant_id": variant_id, "quantity": 1}
          ],
          "customer": {
            "first_name": "Test",
            "last_name": "Buyer",
            "email": customer_email
          },
          "financial_status": "paid",
          "billing_address": {
            "first_name": "Test",
            "last_name": "Buyer",
            "address1": "123 Test St",
            "city": "Testville",
            "country": "US"
          }
        }
      }

      resp = requests.post(f"{API_BASE}/orders.json", headers=REST_HEADERS, json=order_payload, timeout=10)
      resp.raise_for_status()
      order = resp.json().get("order")
      if not order:
        print("❌ Failed to create order via REST API")
        return None

      order_id = order.get("admin_graphql_api_id") or order.get("id")
      order_name = order.get("name")
      total_price = order.get("total_price")
      currency = order.get("currency")

      print(f"\n🎉 SUCCESS! Order created:")
      print(f"   Order Name: {order_name}")
      print(f"   Order GID: {order_id}")
      print(f"   Total: ${total_price} {currency}")
      print(f"\n📋 Use this GID to test your app:")
      print(f"   {order_id}")
      print(f"\n🌐 Test at: http://localhost:5001/redeem")

      return order_id
    except requests.exceptions.RequestException as e:
      print(f"❌ Connection error: {e}")
      return None
    except Exception as e:
      print(f"❌ Unexpected error: {e}")
      return None


if __name__ == "__main__":
    print("=" * 60)
    print("Shopify Test Order Creator")
    print("=" * 60)
    print()
    
    # Check if credentials are configured
    if not SHOPIFY_API_URL or SHOPIFY_API_URL == "https://testingcustomapp-2.myshopify.com.myshopify.com/admin/api/2024-10/graphql.json":
        print("❌ SHOPIFY_API_URL not configured in .env file")
        exit(1)
    
    if not SHOPIFY_ACCESS_TOKEN or SHOPIFY_ACCESS_TOKEN.startswith("shpat_xxx"):
        print("❌ SHOPIFY_ACCESS_TOKEN not configured in .env file")
        exit(1)
    
    # Create a test order
    print("Creating test order with:")
    print("  - Email: test@example.com")
    print("  - Amount: $50.00")
    print()
    
    order_id = create_test_order(
        customer_email="test@example.com",
        amount=50.00
    )
    
    if order_id:
        print("\n✅ Test order created successfully!")
        print("\nNext steps:")
        print("1. Copy the Order GID above")
        print("2. Go to http://localhost:5001/redeem")
        print("3. Paste the Order GID")
        print("4. Enter voucher code: TEST123")
        print("5. Click 'Redeem'")
    else:
        print("\n❌ Failed to create test order")
        print("\nTroubleshooting:")
        print("- Verify your SHOPIFY_ACCESS_TOKEN is correct")
        print("- Make sure your custom app has 'write_orders' permission")
        print("- Check if your Shopify plan allows draft orders")
