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
    return Order(id=order_node["id"], name=order_node.get("name"), total_price=total_amount,
                 currency=currency, financial_status=order_node.get("financialStatus"),
                 line_items=items, customer=cust)

def add_order_note(order_id: str, note: str) -> bool:
    data = _post_graphql(ADD_ORDER_NOTE_MUTATION, {"id": order_id, "note": note})
    result = data.get("orderUpdate")
    if not result:
        return False
    if result.get("userErrors"):
        raise ShopifyGraphQLError(result["userErrors"])
    return True
