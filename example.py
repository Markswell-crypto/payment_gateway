"""
Example usage of the Daraja client.
"""

from daraja import DarajaClient, DarajaError

def main():
    # Initialize the client
    # Replace these with your actual credentials from Safaricom Daraja portal
    client = DarajaClient(
        consumer_key="your_consumer_key",
        consumer_secret="your_consumer_secret",
        environment="sandbox"  # Change to "production" when going live
    )

    try:
        # Example: Initiate an STK Push
        response = client.stk_push(
            phone_number="254708374149",  # Replace with the phone number to prompt
            amount=1.0,  # Amount in KES
            account_reference="ExamplePay",
            transaction_desc="Payment for goods",
            callback_url="https://yourdomain.com/callback",  # Replace with your callback URL
            party_b="174379",  # Replace with your shortcode or till number
            passkey="your_passkey_from_daraja"  # Replace with your passkey
        )
        print("STK Push response:", response)
        
        # Example: Check transaction status (requires proper security credential implementation)
        # Uncomment and fill in the details below to test transaction status
        """
        try:
            status_response = client.transaction_status(
                inquiry_request_id="some_transaction_id_from_stk_push",
                party_a="174379",  # Shortcode receiving the transaction
                party_b="174379",  # Shortcode receiving the transaction (same as party_a for C2B)
                remarks="Transaction status inquiry",
                occasion="Payment verification",
                passkey="your_passkey_from_daraja",  # Your passkey from Daraja
                initiator="your_initiator_username",  # Your initiator username from Daraja
                queue_timeout_url="https://yourdomain.com/queuetimeout",  # Optional
                result_url="https://yourdomain.com/result"  # Optional
            )
            print("Transaction status response:", status_response)
        except DarajaError as e:
            print(f"Daraja error in transaction status: {e}")
        """
    except DarajaError as e:
        print(f"Daraja error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")

if __name__ == "__main__":
    main()