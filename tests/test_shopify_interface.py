"""Test suite for Shopify interface module."""

import pytest
from unittest.mock import patch, MagicMock
from shopify_interface import get_order_by_gid, add_order_note
from domain_objs import Order
from exceptions import ShopifyGraphQLError, ShopifyConnectionError


@patch('shopify_interface._post_graphql')
def test_get_order_by_gid_success(mock_post_graphql):
    """Test successful order retrieval by GID."""
    mock_post_graphql.return_value = {
        'order': {
            'id': 'gid://shopify/Order/123456789',
            'name': '#1001',
            'totalPriceSet': {
                'presentmentMoney': {
                    'amount': '50.00',
                    'currencyCode': 'USD'
                }
            },
            'customer': {
                'id': 'gid://shopify/Customer/123',
                'email': 'customer@example.com',
                'firstName': 'John',
                'lastName': 'Doe'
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
    
    order = get_order_by_gid('gid://shopify/Order/123456789')
    
    assert order is not None
    assert isinstance(order, Order)
    assert order.name == '#1001'
    assert str(order.total_price) == '50.00'
    assert order.currency == 'USD'
    assert order.customer.email == 'customer@example.com'
    assert len(order.line_items) == 1


@patch('shopify_interface._post_graphql')
def test_get_order_by_gid_not_found(mock_post_graphql):
    """Test order retrieval when order not found."""
    mock_post_graphql.return_value = {'order': None}
    
    order = get_order_by_gid('gid://shopify/Order/999999999')
    
    assert order is None


@patch('shopify_interface._post_graphql')
def test_add_order_note_success(mock_post_graphql):
    """Test successful order note addition."""
    mock_post_graphql.return_value = {
        'orderUpdate': {
            'order': {
                'id': 'gid://shopify/Order/123456789',
                'note': "Voucher 'TEST123' redeemed"
            },
            'userErrors': []
        }
    }
    
    result = add_order_note('gid://shopify/Order/123456789', "Voucher 'TEST123' redeemed")
    
    assert result is True


@patch('shopify_interface._post_graphql')
def test_add_order_note_with_errors(mock_post_graphql):
    """Test order note addition with GraphQL errors."""
    mock_post_graphql.return_value = {
        'orderUpdate': {
            'order': None,
            'userErrors': [
                {'field': 'id', 'message': 'Order not found'}
            ]
        }
    }
    
    with pytest.raises(ShopifyGraphQLError):
        add_order_note('gid://shopify/Order/999', 'Test note')


@patch('shopify_interface.requests.post')
def test_graphql_connection_error(mock_post):
    """Test GraphQL request connection error."""
    import requests
    mock_post.side_effect = requests.ConnectionError('Connection refused')
    
    with pytest.raises(ShopifyConnectionError):
        get_order_by_gid('gid://shopify/Order/123')
