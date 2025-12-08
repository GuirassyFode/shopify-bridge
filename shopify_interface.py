# shopify_interface.py
"""
Thin synchronous Shopify GraphQL wrapper with mapping to domain objects.
Retries transient failures and raises for client errors.
"""

import os
import requests
from decimal import Decimal
from typing import Optional
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from domain_objs import Order, LineItem, Customer
from exceptions import ShopifyGraphQLError, ShopifyConnectionError, OrderNotFoundError

SHOPIFY_API_URL = os.getenv("SHOPIFY_API_URL")
SHOPIFY_ACCESS_TOKEN = os.getenv("SHOPIFY_ACCESS_TOKEN")
REQUEST_TIMEOUT_SECONDS = int(os.getenv("REQUEST_TIMEOUT_SECONDS", "10"))

HEADERS = {
    "Content-Type": "application/json",
    "X-Shopify-Access-Token": SHOPIFY_ACCESS_TOKEN
}

# Retry on network errors and 5xx server errors
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=0.5, max=4),
       retry=retry_if_exception_type((requests.exceptions.RequestException,)))
def _post_graphql(query: str, variables: dict = None) -> dict:
    try:
        payload = {"query": query, "variables": variables or {}}
        resp = requests.post(SHOPIFY_API_URL, headers=HEADERS, json=payload, timeout=REQUEST_TIMEOUT_SECONDS)
        resp.raise_for_status()
        payload = resp.json()
        if "errors" in payload:
            raise ShopifyGraphQLError(payload['errors'])
        return payload.get("data", {})
    except requests.exceptions.RequestException as e:
        raise ShopifyConnectionError(f"Failed to connect to Shopify: {e}") from e

GET_ORDER_QUERY = """
query getOrder($gid: ID!) {
  order(id: $gid) {
    id
    name
    totalPriceSet { presentmentMoney { amount currencyCode } }
    customer { id email firstName lastName }
    lineItems(first: 50) {
      nodes {
        id
        title
        quantity
        originalUnitPriceSet { presentmentMoney { amount currencyCode } }
      }
    }
  }
}
"""

ADD_ORDER_NOTE_MUTATION = """
mutation addNote($id: ID!, $note: String!) {
  orderUpdate(input: {id: $id, note: $note}) {
    order { id note }
    userErrors { field message }
  }
}
"""

def _parse_money(amount_str: Optional[str]) -> Decimal:
    try:
        return Decimal(amount_str) if amount_str is not None else Decimal("0.00")
    except Exception:
        return Decimal("0.00")

def get_order_by_gid(gid: str) -> Optional[Order]:
    data = _post_graphql(GET_ORDER_QUERY, {"gid": gid})
    order_node = data.get("order")
    if not order_node:
        return None
    total_amount = _parse_money(order_node["totalPriceSet"]["presentmentMoney"]["amount"])
    currency = order_node["totalPriceSet"]["presentmentMoney"]["currencyCode"]
    cust = None
    if order_node.get("customer"):
        c = order_node["customer"]
        cust = Customer(id=c.get("id"), email=c.get("email"), first_name=c.get("firstName"), last_name=c.get("lastName"))
    items = []
    for n in order_node["lineItems"]["nodes"]:
        price = _parse_money(n["originalUnitPriceSet"]["presentmentMoney"]["amount"])
        items.append(LineItem(id=n["id"], title=n["title"], quantity=int(n["quantity"]), price=price))
    # Note: GraphQL schema may not expose `financialStatus` in all API versions; set to None if missing
    return Order(id=order_node["id"], name=order_node.get("name"), total_price=total_amount,
           currency=currency, financial_status=None,
           line_items=items, customer=cust)

def add_order_note(order_id: str, note: str) -> bool:
    data = _post_graphql(ADD_ORDER_NOTE_MUTATION, {"id": order_id, "note": note})
    result = data.get("orderUpdate")
    if not result:
        return False
    if result.get("userErrors"):
        raise ShopifyGraphQLError(result["userErrors"])
    return True


def list_orders(limit: int = 25):
  """Fetch recent orders via the REST Admin API and return a list of dicts with basic fields.

  This helper derives a REST base URL from the configured GraphQL URL by removing
  the trailing '/graphql.json'. It returns a list of dictionaries suitable for
  rendering in templates.
  """
  # Derive REST base URL from GRAPHQL endpoint
  rest_base = SHOPIFY_API_URL
  if rest_base.endswith("/graphql.json"):
    rest_base = rest_base[: -len("/graphql.json")]
  if not rest_base.endswith("/"):
    rest_base += "/"
  url = rest_base + "orders.json"
  params = {"limit": limit}
  try:
    resp = requests.get(url, headers=HEADERS, params=params, timeout=REQUEST_TIMEOUT_SECONDS)
    resp.raise_for_status()
    payload = resp.json()
    orders = []
    for o in payload.get("orders", []):
      total = _parse_money(o.get("total_price"))
      created_at = o.get("created_at")
      # Build lightweight dict for template rendering
      cust = None
      if o.get("customer"):
        c = o["customer"]
        cust = {"id": str(c.get("id")), "email": c.get("email"), "first_name": c.get("first_name"), "last_name": c.get("last_name")}
      items = []
      for li in o.get("line_items", []):
        price = _parse_money(li.get("price"))
        items.append({"id": str(li.get("id")), "title": li.get("title"), "quantity": int(li.get("quantity", 0)), "price": str(price)})
      orders.append({
        "id": o.get("admin_graphql_api_id") or str(o.get("id")),
        "numeric_id": str(o.get("id")),
        "name": o.get("name"),
        "total_price": str(total),
        "currency": o.get("currency") or o.get("currency_code"),
        "financial_status": o.get("financial_status"),
        "created_at": created_at,
        "customer": cust,
        "line_items": items,
      })
    return orders
  except requests.exceptions.HTTPError as e:
    # Provide clearer guidance for authentication issues
    status = None
    try:
      status = e.response.status_code
    except Exception:
      pass
    if status == 401:
      raise ShopifyConnectionError("Unauthorized: check SHOPIFY_ACCESS_TOKEN is valid and has the 'read_orders' scope (or appropriate admin scopes).") from e
    raise ShopifyConnectionError(f"Failed to fetch orders: {e}") from e
  except requests.exceptions.RequestException as e:
    raise ShopifyConnectionError(f"Failed to fetch orders: {e}") from e
