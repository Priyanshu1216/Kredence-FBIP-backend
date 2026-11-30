import os
import requests

CASHFREE_ENV = os.environ.get("CASHFREE_ENV", "PROD").strip().upper()
CASHFREE_BASE_URL = (
    "https://api.cashfree.com/pg/orders"
    if CASHFREE_ENV in ("PROD", "PRODUCTION")
    else "https://sandbox.cashfree.com/pg/orders"
)

CLIENT_ID = os.environ.get("CASHFREE_APP_ID") or os.environ.get("CLIENT_ID", "")
CLIENT_SECRET = os.environ.get("CASHFREE_SECRET_KEY") or os.environ.get("CLIENT_SECRET", "")

def _cf_headers():
    return {
        "accept": "application/json",
        "content-type": "application/json",
        "x-api-version": "2023-08-01",
        "x-client-id": CLIENT_ID,
        "x-client-secret": CLIENT_SECRET,
    }

def create_cashfree_order(order_id: str, amount: float, customer_id: str, customer_phone: str, customer_email: str):
    if not CLIENT_ID or not CLIENT_SECRET:
        return {"message": "Payment gateway keys not configured on server yet."}

    payload = {
        "order_id": order_id,
        "order_amount": amount,
        "order_currency": "INR",
        "customer_details": {
            "customer_id": customer_id,
            "customer_email": customer_email,
            "customer_phone": customer_phone,
        },
        "order_meta": {
            "return_url": f"https://oredial.vercel.app/dashboard?order_id={order_id}"
        },
    }

    response = requests.post(CASHFREE_BASE_URL, json=payload, headers=_cf_headers(), timeout=15)
    return response.json()

def verify_cashfree_order(order_id: str):
    if not CLIENT_ID or not CLIENT_SECRET or not order_id:
        return False, "Missing order_id or gateway credentials"
    url = f"{CASHFREE_BASE_URL}/{order_id}"
    res = requests.get(url, headers=_cf_headers(), timeout=15)
    if res.status_code != 200:
        return False, "Unable to verify order with Cashfree"
    data = res.json()
    if data.get("order_status") == "PAID":
        return True, data
    return False, f"Order status is {data.get('order_status')}"
