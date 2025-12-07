"""Test suite for Shopify Bridge application."""

import pytest
from unittest.mock import patch, MagicMock
from app import app, idempotency_key


@pytest.fixture
def client():
    """Create test client."""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


@pytest.fixture
def mock_redis(mocker):
    """Mock Redis client."""
    mock = MagicMock()
    mocker.patch('app.redis_client', mock)
    return mock


def test_redeem_get_returns_form(client):
    """Test GET /redeem returns form page."""
    response = client.get('/redeem')
    assert response.status_code == 200
    assert b'Redeem Your Voucher' in response.data
    assert b'csrf_token' in response.data


def test_redeem_missing_fields(client):
    """Test POST /redeem with missing fields."""
    response = client.post('/redeem', data={
        'order_gid': '',
        'voucher_code': ''
    })
    assert response.status_code == 400
    assert b'Missing' in response.data or b'enter both' in response.data


def test_redeem_invalid_gid_format(client):
    """Test POST /redeem with invalid GID format."""
    response = client.post('/redeem', data={
        'order_gid': 'invalid-gid-format',
        'voucher_code': 'TEST123'
    })
    assert response.status_code == 400
    assert b'Invalid' in response.data or b'gid://shopify/Order' in response.data


def test_redeem_voucher_too_short(client):
    """Test POST /redeem with voucher code too short."""
    response = client.post('/redeem', data={
        'order_gid': 'gid://shopify/Order/123456789',
        'voucher_code': 'AB'
    })
    assert response.status_code == 400
    assert b'at least 3' in response.data or b'too short' in response.data


def test_redeem_voucher_invalid_chars(client):
    """Test POST /redeem with invalid characters in voucher."""
    response = client.post('/redeem', data={
        'order_gid': 'gid://shopify/Order/123456789',
        'voucher_code': 'TEST@#$!'
    })
    assert response.status_code == 400
    assert b'Invalid' in response.data or b'characters' in response.data


@patch('app.get_order_by_gid')
def test_redeem_order_not_found(mock_get_order, client, mock_redis):
    """Test POST /redeem when order not found."""
    mock_get_order.return_value = None
    mock_redis.setnx.return_value = True
    
    response = client.post('/redeem', data={
        'order_gid': 'gid://shopify/Order/999999999',
        'voucher_code': 'TEST123'
    })
    
    assert response.status_code == 404
    assert b'not found' in response.data or b'Not Found' in response.data


def test_idempotency_key_format():
    """Test idempotency key generation."""
    key = idempotency_key('user123', 'gid://shopify/Order/123', 'TEST123')
    assert key == 'redeem:user123:gid://shopify/Order/123:TEST123'
    assert 'redeem:' in key
    assert 'user123' in key


def test_index_route(client):
    """Test GET / returns order list page."""
    response = client.get('/')
    assert response.status_code == 200
