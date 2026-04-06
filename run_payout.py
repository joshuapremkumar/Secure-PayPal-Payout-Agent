from payout_service import execute_payout, UnauthorizedError, MfaError

try:
    result = execute_payout(
        "1.00", "payout-sdk-1@paypal.com", user_role="admin", otp="123456"
    )

    if "error" in result:
        print(f"Error: {result['error']}")
    else:
        print(f"Payout Batch ID: {result['batch_id']}")
        print(f"Payout Status: {result['status']}")
except UnauthorizedError as e:
    print(f"Unauthorized: {e}")
except MfaError as e:
    print(f"MFA Failed: {e}")
