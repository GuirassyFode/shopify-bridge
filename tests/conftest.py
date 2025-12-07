"""Pytest configuration and fixtures."""

import pytest
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))


@pytest.fixture
def mock_shopify_order():
    """Return mock Shopify order response."""
    return {
        'order': {
            'id': 'gid://shopify/Order/7018781507888',
            'name': '#1001',
            'totalPriceSet': {
                'presentmentMoney': {
                    'amount': '50.00',
                    'currencyCode': 'USD'
                }
            },
            'customer': {
                'id': 'gid://shopify/Customer/123',
                'email': 'test@example.com',
                'firstName': 'Test',
                'lastName': 'User'
            },
            'lineItems': {
                'nodes': [
                    {
                        'id': 'gid://shopify/LineItem/123',
                        'title': 'Test Product',
                        'quantity': 1,
                        'originalUnitPriceSet': {
                            'presentmentMoney': {
                                'amount': '50.00',
                                'currencyCode': 'USD'
                            }
                        }
                    }
                ]
            }
        }
    }


def pytest_configure(config):
    """Configure pytest."""
    # Register custom markers
    config.addinivalue_line(
        "markers", "integration: mark test as integration test (slow)"
    )
    config.addinivalue_line(
        "markers", "unit: mark test as unit test (fast)"
    )
