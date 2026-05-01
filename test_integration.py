"""
Integration test for the Daraja client.
This test verifies that the client is properly structured and handles errors appropriately.
"""

import sys
import os

# Add the current directory to the path so we can import daraja
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from daraja import DarajaClient, DarajaError, DarajaAuthenticationError, DarajaRequestError
from daraja.exceptions import DarajaValidationError

def test_client_structure():
    """Test that the client has the expected structure and methods."""
    print("Testing client structure...")
    
    client = DarajaClient(
        consumer_key="test_key",
        consumer_secret="test_secret",
        environment="sandbox"
    )
    
    # Check that expected methods exist
    assert hasattr(client, 'stk_push')
    assert hasattr(client, 'transaction_status')
    assert hasattr(client, '_get_access_token')
    assert hasattr(client, '_make_request')
    print("✓ Client has expected methods")

def test_exception_hierarchy():
    """Test that exceptions are properly structured."""
    print("\nTesting exception hierarchy...")
    
    # All custom exceptions should inherit from DarajaError
    assert issubclass(DarajaRequestError, DarajaError)
    assert issubclass(DarajaAuthenticationError, DarajaError)
    assert issubclass(DarajaValidationError, DarajaError)
    
    # Test that we can catch specific exceptions
    try:
        raise DarajaValidationError("Test validation error")
    except DarajaValidationError as e:
        assert str(e) == "Test validation error"
        print("✓ DarajaValidationError works correctly")
    
    try:
        raise DarajaAuthenticationError("Test auth error")
    except DarajaAuthenticationError as e:
        assert str(e) == "Test auth error"
        print("✓ DarajaAuthenticationError works correctly")
    
    try:
        raise DarajaRequestError("Test request error")
    except DarajaRequestError as e:
        assert str(e) == "Test request error"
        print("✓ DarajaRequestError works correctly")
        
    # Test that we can catch all with base exception
    try:
        raise DarajaRequestError("Test error")
    except DarajaError as e:
        assert str(e) == "Test error"
        print("✓ DarajaError base class works correctly")

def test_password_generation():
    """Test the password generation logic (without making actual API calls)."""
    print("\nTesting password generation logic...")
    
    client = DarajaClient(
        consumer_key="test_key",
        consumer_secret="test_secret",
        environment="sandbox"
    )
    
    # We can't easily test the internal password generation without exposing it,
    # but we can verify that the stk_push method validates inputs correctly
    # which indirectly tests that it's trying to generate a password
    
    # Test that missing passkey raises validation error
    try:
        client.stk_push(
            phone_number="254708374149",
            amount=1.0,
            account_reference="Test",
            transaction_desc="Test",
            callback_url="https://example.com/callback",
            party_b="174379"
            # Missing passkey
        )
        assert False, "Should have raised DarajaValidationError"
    except DarajaValidationError as e:
        assert "passkey must be provided" in str(e)
        print("✓ Passkey validation works correctly")

def test_url_construction():
    """Test that URLs are constructed correctly."""
    print("\nTesting URL construction...")
    
    # Test sandbox
    client_sandbox = DarajaClient(
        consumer_key="test_key",
        consumer_secret="test_secret",
        environment="sandbox"
    )
    assert client_sandbox.base_url == "https://sandbox.safaricom.co.ke"
    print("✓ Sandbox URL correct")
    
    # Test production
    client_prod = DarajaClient(
        consumer_key="test_key",
        consumer_secret="test_secret",
        environment="production"
    )
    assert client_prod.base_url == "https://api.safaricom.co.ke"
    print("✓ Production URL correct")

def test_token_storage():
    """Test that token storage attributes exist."""
    print("\nTesting token storage...")
    
    client = DarajaClient(
        consumer_key="test_key",
        consumer_secret="test_secret",
        environment="sandbox"
    )
    
    # Check that token attributes exist (even if None initially)
    assert hasattr(client, 'access_token')
    assert hasattr(client, 'token_expires_at')
    print("✓ Token storage attributes exist")

if __name__ == "__main__":
    print("Running Daraja client integration tests...\n")
    
    test_client_structure()
    test_exception_hierarchy()
    test_password_generation()
    test_url_construction()
    test_token_storage()
    
    print("\n✓ All integration tests passed!")
    print("\nNote: These tests verify the client structure and error handling.")
    print("Actual API calls require valid credentials and would need to be tested separately.")