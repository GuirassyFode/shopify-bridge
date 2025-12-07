# domain_objs.py
from dataclasses import dataclass, field
from decimal import Decimal
from typing import List, Optional

@dataclass
class Customer:
    id: str
    email: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None

@dataclass
class Voucher:
    code: str
    amount: Decimal  # or percentage if you prefer
    currency: str
    redeemed: bool = False

@dataclass
class LineItem:
    id: str
    title: str
    quantity: int
    price: Decimal

@dataclass
class Order:
    id: str  # Shopify internal ID (gid)
    name: Optional[str] = None
    total_price: Decimal = Decimal("0.00")
    currency: Optional[str] = None
    financial_status: Optional[str] = None
    line_items: List[LineItem] = field(default_factory=list)
    customer: Optional[Customer] = None

@dataclass
class Transaction:
    id: str
    order_id: str
    voucher_code: str
    status: str  # e.g., "SUCCESS", "FAILED", "PENDING"
    metadata: dict = field(default_factory=dict)
