import requests
import base64
from datetime import datetime, timezone
from typing import Optional, Dict, Any
from .exceptions import DarajaError, DarajaRequestError, DarajaAuthenticationError, DarajaValidationError


class DarajaClient:
    """
    A client for the M-Pesa Daraja API.
    """

    def __init__(
        self,
        consumer_key: str,
        consumer_secret: str,
        environment: str = "sandbox",
        timeout: int = 30,
    ):
        """
        Initialize the Daraja client.

        Args:
            consumer_key: The consumer key provided by Safaricom.
            consumer_secret: The consumer secret provided by Safaricom.
            environment: Either 'sandbox' or 'production'. Defaults to 'sandbox'.
            timeout: Request timeout in seconds. Defaults to 30.
        """
        if not consumer_key or not consumer_secret:
            raise DarajaValidationError("Consumer key and secret must be provided")
            
        self.consumer_key = consumer_key.strip()
        self.consumer_secret = consumer_secret.strip()
        self.environment = environment.lower().strip()
        self.timeout = timeout

        if self.environment not in ["sandbox", "production"]:
            raise DarajaValidationError("Environment must be either 'sandbox' or 'production'")

        # Set base URLs
        if self.environment == "sandbox":
            self.base_url = "https://sandbox.safaricom.co.ke"
        else:
            self.base_url = "https://api.safaricom.co.ke"

        self.access_token: Optional[str] = None
        self.token_expires_at: Optional[datetime] = None

    def _get_access_token(self) -> str:
        """
        Retrieve or refresh the access token from Daraja API.

        Returns:
            str: The access token.

        Raises:
            DarajaAuthenticationError: If authentication fails.
            DarajaRequestError: If there is an issue with the request.
        """
        # If we have a valid token, return it
        now = datetime.now(timezone.utc)
        if (self.access_token and self.token_expires_at and 
            self.token_expires_at.tzinfo is not None and 
            now < self.token_expires_at):
            return self.access_token

        # Otherwise, request a new token
        url = f"{self.base_url}/oauth/v1/generate?grant_type=client_credentials"
        credentials = f"{self.consumer_key}:{self.consumer_secret}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()

        headers = {
            "Authorization": f"Basic {encoded_credentials}",
            "Content-Type": "application/json",
        }

        try:
            response = requests.get(url, headers=headers, timeout=self.timeout)
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            raise DarajaRequestError(f"Failed to get access token: {str(e)}") from e

        try:
            data = response.json()
            self.access_token = data["access_token"]
            # The token is valid for 1 hour, we'll subtract 5 minutes to be safe
            expires_in = data.get("expires_in", 3600)
            # Store expiry time as timezone-aware UTC datetime
            self.token_expires_at = datetime.now(timezone.utc).timestamp() + expires_in - 300
            return self.access_token
        except (KeyError, ValueError) as e:
            raise DarajaAuthenticationError("Invalid response from Daraja API when getting access token") from e

    def _make_request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Make a request to the Daraja API.

        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint (without base URL)
            data: JSON data to send in the body (for POST, PUT)
            params: Query parameters (for GET)

        Returns:
            Dict[str, Any]: The JSON response from the API.

        Raises:
            DarajaRequestError: If the request fails.
            DarajaError: For other Daraja-specific errors.
        """
        if not endpoint.startswith('/'):
            raise DarajaValidationError("Endpoint must start with '/'")
            
        access_token = self._get_access_token()
        url = f"{self.base_url}{endpoint}"

        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        }

        try:
            response = requests.request(
                method,
                url,
                json=data,
                params=params,
                headers=headers,
                timeout=self.timeout,
            )
            # If the response is not successful, raise an exception
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            # Try to get error details from response if available
            status_code = None
            response_text = None
            if e.response is not None:
                status_code = e.response.status_code
                try:
                    response_text = e.response.text
                except Exception:
                    pass
            raise DarajaRequestError(
                f"Request to Daraja API failed: {str(e)}",
                status_code=status_code,
                response=response_text,
            ) from e

        try:
            return response.json()
        except ValueError as e:
            raise DarajaRequestError("Invalid JSON response from Daraja API") from e

    # We'll implement specific API methods below

    def stk_push(
        self,
        phone_number: str,
        amount: float,
        account_reference: str,
        transaction_desc: str,
        callback_url: str,
        party_a: Optional[str] = None,
        party_b: Optional[str] = None,
        passkey: Optional[str] = None,
        timestamp: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Initiate an STK Push (Lipa na M-Pesa Online) transaction.

        Args:
            phone_number: The phone number that will receive the STK push (format: 254XXXXXXXXX).
            amount: The amount to be transacted.
            account_reference: A reference to the account for the customer.
            transaction_desc: A description of the transaction.
            callback_url: The URL that will receive the callback from Daraja.
            party_a: The phone number sending the money (defaults to phone_number).
            party_b: The organization receiving the money (shortcode).
            passkey: The passkey from Daraja (for password generation).
            timestamp: Timestamp in format YYYYMMDDHHmmss (defaults to current time).

        Returns:
            Dict[str, Any]: The response from the Daraja API.

        Note:
            For the password, we need to generate it using the formula:
            Base64(str(BusinessShortCode + Passkey + Timestamp))
        """
        # Validate required parameters
        if not phone_number or not isinstance(phone_number, str):
            raise DarajaValidationError("Phone number must be a non-empty string")
        if not account_reference or not isinstance(account_reference, str):
            raise DarajaValidationError("Account reference must be a non-empty string")
        if not transaction_desc or not isinstance(transaction_desc, str):
            raise DarajaValidationError("Transaction description must be a non-empty string")
        if not callback_url or not isinstance(callback_url, str):
            raise DarajaValidationError("Callback URL must be a non-empty string")
        
        # Set defaults
        if party_a is None:
            party_a = phone_number
        if party_b is None:
            # In a real implementation, you would get this from your Daraja dashboard
            raise DarajaValidationError("party_b (shortcode) must be provided")
        if passkey is None:
            raise DarajaValidationError("passkey must be provided for password generation")
        if timestamp is None:
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")

        # Validate phone number format (basic check)
        phone_number = phone_number.strip()
        if not phone_number.isdigit() or len(phone_number) != 12 or not phone_number.startswith("254"):
            raise DarajaValidationError("Phone number must be in format 254XXXXXXXXX")

        # Validate amount
        if not isinstance(amount, (int, float)) or amount <= 0:
            raise DarajaValidationError("Amount must be a positive number")
        # Ensure amount doesn't exceed reasonable limits (Daraja has limits)
        if amount > 1000000:  # 1M KES limit as example
            raise DarajaValidationError("Amount exceeds maximum allowed limit")

        # Validate timestamp format if provided
        if timestamp is not None:
            if not isinstance(timestamp, str) or len(timestamp) != 14 or not timestamp.isdigit():
                raise DarajaValidationError("Timestamp must be in format YYYYMMDDHHmmss")

        # Validate party_a if provided
        if party_a is not None:
            party_a = party_a.strip()
            if not party_a.isdigit() or len(party_a) != 12 or not party_a.startswith("254"):
                raise DarajaValidationError("PartyA must be in format 254XXXXXXXXX")

        # Validate party_b
        party_b = party_b.strip()
        if not party_b or not party_b.isdigit():
            raise DarajaValidationError("PartyB must be a non-empty numeric string")

        # Validate passkey
        passkey = passkey.strip()
        if not passkey:
            raise DarajaValidationError("Passkey must be a non-empty string")

        # Generate password
        data_to_encode = f"{party_b}{passkey}{timestamp}"
        password = base64.b64encode(data_to_encode.encode()).decode()

        # Prepare request
        payload = {
            "BusinessShortCode": party_b,
            "Password": password,
            "Timestamp": timestamp,
            "TransactionType": "CustomerPayBillOnline",
            "Amount": int(amount),  # Amount should be integer
            "PartyA": party_a,
            "PartyB": party_b,
            "PhoneNumber": phone_number,
            "CallBackURL": callback_url.strip(),
            "AccountReference": account_reference.strip(),
            "TransactionDesc": transaction_desc.strip(),
        }

        return self._make_request("POST", "/mpesa/stkpush/v1/processrequest", data=payload)

    # Additional methods can be added here, e.g., for transaction status, reversal, etc.

    def transaction_status(
        self,
        inquiry_request_id: str,
        party_a: str,
        party_b: str,
        remarks: str,
        occasion: str,
        passkey: str,
        timestamp: Optional[str] = None,
        initiator: Optional[str] = None,
        queue_timeout_url: Optional[str] = None,
        result_url: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Check the status of a transaction.

        Args:
            inquiry_request_id: A unique identifier for the inquiry.
            party_a: The shortcode or till number receiving the transaction.
            party_b: The shortcode or till number receiving the transaction (same as party_a for C2B).
            remarks: Remarks for the transaction.
            occasion: Occasion for the transaction.
            passkey: The passkey from Daraja (for password generation).
            timestamp: Timestamp in format YYYYMMDDHHmmss (defaults to current time).
            initiator: Initiator username from Daraja dashboard (required for security).
            queue_timeout_url: URL to handle timeout scenarios (optional but recommended).
            result_url: URL to handle transaction results (optional but recommended).

        Returns:
            Dict[str, Any]: The response from the Daraja API.

        Note:
            For the SecurityCredential, you need to:
            1. Generate password string: PartyB + Passkey + Timestamp
            2. Encrypt the password with the initiator's public key provided by Safaricom
            3. Base64 encode the encrypted result
            This implementation currently uses a placeholder and should be updated
            with proper encryption in production.
        """
        # Validate required parameters
        if not inquiry_request_id or not isinstance(inquiry_request_id, str):
            raise DarajaValidationError("Inquiry request ID must be a non-empty string")
        if not party_a or not isinstance(party_a, str):
            raise DarajaValidationError("PartyA must be a non-empty string")
        if not party_b or not isinstance(party_b, str):
            raise DarajaValidationError("PartyB must be a non-empty string")
        if not remarks or not isinstance(remarks, str):
            raise DarajaValidationError("Remarks must be a non-empty string")
        if not occasion or not isinstance(occasion, str):
            raise DarajaValidationError("Occasion must be a non-empty string")
        if not passkey or not isinstance(passkey, str):
            raise DarajaValidationError("Passkey must be a non-empty string")
        if not initiator or not isinstance(initiator, str):
            raise DarajaValidationError("Initiator username must be provided for security")

        if timestamp is None:
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")

        # Validate timestamp format if provided
        if timestamp is not None:
            if not isinstance(timestamp, str) or len(timestamp) != 14 or not timestamp.isdigit():
                raise DarajaValidationError("Timestamp must be in format YYYYMMDDHHmmss")

        # Validate numeric values
        party_a = party_a.strip()
        party_b = party_b.strip()
        if not party_a.isdigit():
            raise DarajaValidationError("PartyA must be numeric")
        if not party_b.isdigit():
            raise DarajaValidationError("PartyB must be numeric")

        # Validate passkey
        passkey = passkey.strip()
        if not passkey:
            raise DarajaValidationError("Passkey must be a non-empty string")

        # Validate initiator
        initiator = initiator.strip()
        if not initiator:
            raise DarajaValidationError("Initiator must be a non-empty string")

        # Validate optional URLs if provided
        if queue_timeout_url is not None:
            if not isinstance(queue_timeout_url, str) or not queue_timeout_url.startswith(('http://', 'https://')):
                raise DarajaValidationError("Queue timeout URL must be a valid HTTP/HTTPS URL")
        if result_url is not None:
            if not isinstance(result_url, str) or not result_url.startswith(('http://', 'https://')):
                raise DarajaValidationError("Result URL must be a valid HTTP/HTTPS URL")

        # Generate password string (this needs to be encrypted in real implementation)
        data_to_encode = f"{party_b}{passkey}{timestamp}"
        password = base64.b64encode(data_to_encode.encode()).decode()
        
        # WARNING: In a real implementation, you MUST encrypt this password with the 
        # initiator's public key from Safaricom before base64 encoding.
        # Using the raw password as SecurityCredential is insecure and will fail.
        # This is a placeholder that should be replaced with proper encryption.
        security_credential = password  # PLACEHOLDER - REPLACE WITH ENCRYPTED VERSION

        payload = {
            "Initiator": initiator,
            "SecurityCredential": security_credential,
            "CommandID": "TransactionStatusQuery",
            "TransactionID": inquiry_request_id.strip(),
            "PartyA": party_a,
            "PartyB": party_b,
            "Remarks": remarks.strip(),
            "Occasion": occasion.strip(),
        }
        
        # Add optional URLs if provided
        if queue_timeout_url:
            payload["QueueTimeOutURL"] = queue_timeout_url.strip()
        if result_url:
            payload["ResultURL"] = result_url.strip()

        return self._make_request("POST", "/mpesa/transactionstatus/v1/query", data=payload)