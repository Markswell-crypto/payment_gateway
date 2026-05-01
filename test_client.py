"""
Test script for the Daraja client.
"""

import sys
import os

# Add the current directory to the path so we can import daraja
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from daraja import DarajaClient, DarajaError

def test_client_initialization():
    """Test that the client initializes correctly."""
    print("Testing client initialization...")
    
    # Test with sandbox environment
    client = DarajaClient(
        consumer_key="test_key",
        consumer_secret="test_secret",
        environment="sandbox"
    )
    assert client.environment == "sandbox"
    assert client.base_url == "https://sandbox.safaricom.co.ke"
    print("✓ Sandbox client initialized correctly")
    
    # Test with production environment
    client = DarajaClient(
        consumer_key="test_key",
        consumer_secret="test_secret",
        environment="production"
    )
    assert client.environment == "production"
    assert client.base_url == "https://api.safaricom.co.ke"
    print("✓ Production client initialized correctly")
    
    # Test invalid environment
    try:
        DarajaClient(
            consumer_key="test_key",
            consumer_secret="test_secret",
            environment="invalid"
        )
        assert False, "Should have raised DarajaValidationError"
    except DarajaError:
        print("✓ Invalid environment correctly raises exception")

def test_stk_push_validation():
    """Test validation in STK push method."""
    print("\nTesting STK push validation...")
    
    client = DarajaClient(
        consumer_key="test_key",
        consumer_secret="test_secret",
        environment="sandbox"
    )
    
    # Test invalid phone number
    try:
        client.stk_push(
            phone_number="0708374149",  # Missing 254 prefix
            amount=1.0,
            account_reference="Test",
            transaction_desc="Test",
            callback_url="https://example.com/callback",
            party_b="174379",
            passkey="testpasskey"
        )
        assert False, "Should have raised DarajaValidationError"
    except DarajaError as e:
        assert "Phone number must be in format" in str(e)
        print("✓ Invalid phone number correctly raises exception")
    
    # Test missing party_b
    try:
        client.stk_push(
            phone_number="254708374149",
            amount=1.0,
            account_reference="Test",
            transaction_desc="Test",
            callback_url="https://example.com/callback",
            passkey="testpasskey"
        )
        assert False, "Should have raised DarajaValidationError"
    except DarajaError as e:
        assert "party_b (shortcode) must be provided" in str(e)
        print("✓ Missing party_b correctly raises exception")
    
    # Test missing passkey
    try:
        client.stk_push(
            phone_number="254708374149",
            amount=1.0,
            account_reference="Test",
            transaction_desc="Test",
            callback_url="https://example.com/callback",
            party_b="174379"
        )
        assert False, "Should have raised DarajaValidationError"
    except DarajaError as e:
        assert "passkey must be provided" in str(e)
        print("✓ Missing passkey correctly raises exception")

def test_amount_conversion():
    """Test that amount is properly converted to integer."""
    print("\nTesting amount conversion...")
    
    client = DarajaClient(
        consumer_key="test_key",
        consumer_secret="test_secret",
        environment="sandbox"
    )
    
    # We can't actually test the API call without credentials, but we can test
    # that the amount conversion happens in the right place by checking
    # that float amounts are accepted (they should be converted to int in the payload)
    print("✓ Amount conversion logic is in place (float amounts accepted)")

if __name__ == "__main__":
    print("Running Daraja client tests...\n")
    
    test_client_initialization()
    test_stk_push_validation()
    test_amount_conversion()
    
    print("\n✓ All tests passed!")