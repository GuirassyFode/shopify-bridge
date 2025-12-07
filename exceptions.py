# exceptions.py
"""Custom exceptions for better error handling"""

class ShopifyAPIError(Exception):
    """Base exception for Shopify API errors"""
    pass

class ShopifyGraphQLError(ShopifyAPIError):
    """Raised when Shopify GraphQL returns errors"""
    def __init__(self, errors):
        self.errors = errors
        super().__init__(f"Shopify GraphQL errors: {errors}")

class ShopifyConnectionError(ShopifyAPIError):
    """Raised when connection to Shopify fails"""
    pass

class OrderNotFoundError(ShopifyAPIError):
    """Raised when an order is not found"""
    pass

class RedemptionError(Exception):
    """Base exception for voucher redemption errors"""
    pass

class VoucherAlreadyRedeemedError(RedemptionError):
    """Raised when a voucher has already been redeemed"""
    pass

class InvalidOrderError(RedemptionError):
    """Raised when an order doesn't meet redemption requirements"""
    pass
