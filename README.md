# M-Pesa Daraja Python Client

A Python client for the M-Pesa Daraja API, allowing you to integrate M-Pesa payments into your Python applications.

## Features

- STK Push (Lipa na M-Pesa Online)
- Transaction status querying
- Automatic access token management with proper timezone handling
- Comprehensive input validation and sanitization
- Error handling with custom exceptions
- Support for both sandbox and production environments
- Configurable callbacks and initiator credentials

## Installation

```bash
pip install -r requirements.txt
```

Or install the dependencies manually:

```bash
pip install requests>=2.25.1
```

## Usage

### Basic Usage

```python
from daraja import DarajaClient

# Initialize the client
client = DarajaClient(
    consumer_key="your_consumer_key",
    consumer_secret="your_consumer_secret",
    environment="sandbox"  # Change to "production" when going live
)

# Initiate an STK Push
response = client.stk_push(
    phone_number="254708374149",  # Format: 254XXXXXXXXX
    amount=100.0,  # Amount in KES
    account_reference="ExamplePay",
    transaction_desc="Payment for goods",
    callback_url="https://yourdomain.com/callback",  # Your callback URL
    party_b="174379",  # Your shortcode or till number
    passkey="your_passkey_from_daraja"  # Your passkey from Daraja dashboard
)

print(response)
```

### Transaction Status (Requires Proper Security Implementation)

```python
from daraja import DarajaClient

client = DarajaClient(
    consumer_key="your_consumer_key",
    consumer_secret="your_consumer_secret",
    environment="sandbox"
)

# IMPORTANT: For transaction status, you MUST implement proper encryption
# of the SecurityCredential as described in the Security Notes below
response = client.transaction_status(
    inquiry_request_id="some_transaction_id",
    party_a="174379",  # Shortcode receiving transaction
    party_b="174379",  # Shortcode receiving transaction (same as party_a for C2B)
    remarks="Transaction status inquiry",
    occasion="Payment verification",
    passkey="your_passkey_from_daraja",
    initiator="your_initiator_username",  # REQUIRED: From your Daraja dashboard
    queue_timeout_url="https://yourdomain.com/queuetimeout",  # Optional but recommended
    result_url="https://yourdomain.com/result"  # Optional but recommended
)

print(response)
```

### Error Handling

The client raises custom exceptions that you can catch:

```python
from daraja import DarajaError, DarajaRequestError, DarajaAuthenticationError, DarajaValidationError

try:
    response = client.stk_push(...)
except DarajaValidationError as e:
    print(f"Validation error: {e}")
except DarajaAuthenticationError as e:
    print(f"Authentication failed: {e}")
except DarajaRequestError as e:
    print(f"Request failed: {e}")
except DarajaError as e:
    print(f"Daraja error: {e}")
```

## API Reference

### DarajaClient

#### `__init__(consumer_key, consumer_secret, environment='sandbox', timeout=30)`

Initialize the Daraja client.

- `consumer_key`: Your Daraja consumer key (required)
- `consumer_secret`: Your Daraja consumer secret (required)
- `environment`: Either 'sandbox' or 'production' (default: 'sandbox')
- `timeout`: Request timeout in seconds (default: 30)

#### `stk_push(...)`

Initiate an STK Push transaction.

Parameters:
- `phone_number`: Customer's phone number (format: 254XXXXXXXXX, required)
- `amount`: Transaction amount (positive number, required)
- `account_reference`: Account reference for the customer (required)
- `transaction_desc`: Description of the transaction (required)
- `callback_url`: URL to receive the callback from Daraja (required)
- `party_b`: Organization shortcode receiving the money (required)
- `passkey`: Passkey from Daraja dashboard (for password generation, required)
- `party_a`: Phone number sending money (defaults to phone_number)
- `timestamp`: Timestamp in YYYYMMDDHHmmss format (defaults to current time)

Returns: Dictionary with the API response

#### `transaction_status(...)`

Check the status of a transaction.

Parameters:
- `inquiry_request_id`: Unique identifier for the inquiry (required)
- `party_a`: Shortcode or till number receiving the transaction (required)
- `party_b`: Shortcode or till number receiving the transaction (required)
- `remarks`: Remarks for the transaction (required)
- `occasion`: Occasion for the transaction (required)
- `passkey`: Passkey from Daraja (for password generation, required)
- `timestamp`: Timestamp in YYYYMMDDHHmmss format (defaults to current time)
- `initiator`: Initiator username from Daraja dashboard (REQUIRED for security)
- `queue_timeout_url`: URL to handle timeout scenarios (optional but recommended)
- `result_url`: URL to handle transaction results (optional but recommended)

Returns: Dictionary with the API response

## Important Notes

### Security Credentials - CRITICAL

**The current implementation of `transaction_status` uses a PLACEHOLDER for the `SecurityCredential` that is NOT SECURE and WILL NOT WORK with the actual Daraja API.**

In a REAL implementation, you MUST:
1. Get the Initiator username from your Daraja dashboard
2. Generate the password string: `PartyB + Passkey + Timestamp`
3. Encrypt this password with the initiator's public key provided by Safaricom
4. Base64 encode the encrypted result to create the `SecurityCredential`

The client currently includes a clear warning and placeholder implementation. You MUST replace the placeholder with proper encryption before using the transaction status feature in production.

Refer to the [Daraja documentation](https://developer.safaricom.co.ke/docs) for detailed instructions on generating the SecurityCredential, including:
- How to obtain the initiator's public key from Safaricom
- How to perform the RSA encryption required
- Examples in various programming languages

### Input Validation

The client includes comprehensive input validation to prevent common errors:
- Empty/null parameter checking
- Format validation for phone numbers, timestamps, URLs
- Type validation for numeric parameters
- Whitespace stripping from string inputs
- Range validation for amounts

### Callbacks

Make sure to set up your callback URLs to handle the responses from Daraja. The client doesn't include a web server for handling callbacks - you'll need to implement that in your application.

## Testing

For testing purposes, you can use the Safaricom Daraja sandbox environment. You'll need to:
1. Register at [Safaricom Developer Portal](https://developer.safaricom.co.ke/)
2. Create an app to get your consumer key and secret
3. Get the test shortcode and passkey from the sandbox dashboard

## License

MIT