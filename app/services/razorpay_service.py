# # app/services/razorpay_service.py
# import hashlib
# import hmac
# from datetime import datetime
# from typing import Any

# import razorpay

# from app.core.config import settings
# from app.exceptions import BadRequestError


# class RazorpayService:
#     def __init__(self):
#         if not settings.RAZORPAY_KEY_ID or not settings.RAZORPAY_KEY_SECRET:
#             raise RuntimeError(
#                 "Razorpay API keys not configured. Set RAZORPAY_KEY_ID and "
#                 "RAZORPAY_KEY_SECRET in your .env file."
#             )
#         self.client = razorpay.Client(
#             auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
#         )

#     def create_order(
#         self,
#         amount_inr: float,
#         currency: str = "INR",
#         notes: dict[str, Any] | None = None,
#     ) -> dict:
#         """
#         Create a Razorpay order. `amount_inr` is in rupees (converted to paise).
#         Returns the Razorpay order object as a dict.
#         """
#         amount_paise = int(round(amount_inr * 100))
#         data = {
#             "amount": amount_paise,
#             "currency": currency,
#             "receipt": f"order_{int(datetime.utcnow().timestamp())}",
#             "notes": notes or {},
#         }
#         try:
#             return self.client.order.create(data=data)
#         except Exception as exc:
#             raise BadRequestError(f"Failed to create Razorpay order: {exc}")

#     @staticmethod
#     def verify_webhook_signature(raw_body: bytes, razorpay_signature: str) -> bool:
#         """
#         Verify the HMAC-SHA256 signature on an incoming webhook payload.
#         Uses RAZORPAY_WEBHOOK_SECRET (NOT the API key secret).
#         """
#         if not settings.RAZORPAY_WEBHOOK_SECRET:
#             return False
#         expected = hmac.new(
#             settings.RAZORPAY_WEBHOOK_SECRET.encode(),
#             raw_body,
#             hashlib.sha256,
#         ).hexdigest()
#         return hmac.compare_digest(expected, razorpay_signature)




# import hashlib
# import hmac
# from datetime import datetime
# from typing import Any

# import razorpay

# from app.core.config import settings
# from app.exceptions import BadRequestError


# class RazorpayService:
#     def __init__(self):
#         if not settings.RAZORPAY_KEY_ID or not settings.RAZORPAY_KEY_SECRET:
#             raise RuntimeError(
#                 "Razorpay API keys not configured. Set RAZORPAY_KEY_ID and "
#                 "RAZORPAY_KEY_SECRET in your .env file."
#             )
#         self.client = razorpay.Client(
#             auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
#         )

#     def create_order(
#         self,
#         amount_inr: float,
#         currency: str = "INR",
#         notes: dict[str, Any] | None = None,
#     ) -> dict:
#         amount_paise = int(round(amount_inr * 100))
#         data = {
#             "amount": amount_paise,
#             "currency": currency,
#             "receipt": f"order_{int(datetime.utcnow().timestamp())}",
#             "notes": notes or {},
#         }
#         try:
#             return self.client.order.create(data=data)
#         except Exception as exc:
#             raise BadRequestError(f"Failed to create Razorpay order: {exc}")

#     def fetch_order(self, order_id: str) -> dict:
#         try:
#             return self.client.order.fetch(order_id)
#         except Exception as exc:
#             raise BadRequestError(f"Failed to fetch Razorpay order: {exc}")

#     @staticmethod
#     def verify_payment_signature(
#         razorpay_order_id: str,
#         razorpay_payment_id: str,
#         razorpay_signature: str,
#     ) -> bool:
#         if not settings.RAZORPAY_KEY_SECRET:
#             return False
#         expected = hmac.new(
#             settings.RAZORPAY_KEY_SECRET.encode(),
#             f"{razorpay_order_id}|{razorpay_payment_id}".encode(),
#             hashlib.sha256,
#         ).hexdigest()
#         return hmac.compare_digest(expected, razorpay_signature)

#     @staticmethod
#     def verify_webhook_signature(raw_body: bytes, razorpay_signature: str) -> bool:
#         if not settings.RAZORPAY_WEBHOOK_SECRET:
#             return False
#         expected = hmac.new(
#             settings.RAZORPAY_WEBHOOK_SECRET.encode(),
#             raw_body,
#             hashlib.sha256,
#         ).hexdigest()
#         return hmac.compare_digest(expected, razorpay_signature)








# # app/services/razorpay_service.py
# import hashlib
# import hmac
# from datetime import datetime
# from typing import Any

# import razorpay

# from app.core.config import settings
# from app.exceptions import BadRequestError


# class RazorpayService:
#     def __init__(self):
#         if not settings.RAZORPAY_KEY_ID or not settings.RAZORPAY_KEY_SECRET:
#             raise RuntimeError(
#                 "Razorpay API keys not configured. Set RAZORPAY_KEY_ID and "
#                 "RAZORPAY_KEY_SECRET in .env"
#             )
#         self.client = razorpay.Client(
#             auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
#         )

#     def create_order(
#         self,
#         amount_inr: float,
#         currency: str = "INR",
#         notes: dict[str, Any] | None = None,
#         receipt: str | None = None,
#     ) -> dict:
#         amount_paise = int(round(amount_inr * 100))
#         if amount_paise < 100:
#             raise BadRequestError("Minimum payable amount is ₹1.00")
#         data = {
#             "amount": amount_paise,
#             "currency": currency,
#             "receipt": receipt or f"rcpt_{int(datetime.utcnow().timestamp())}",
#             "notes": notes or {},
#         }
#         try:
#             return self.client.order.create(data=data)
#         except Exception as exc:
#             raise BadRequestError(f"Failed to create Razorpay order: {exc}")

#     def fetch_order(self, order_id: str) -> dict:
#         try:
#             return self.client.order.fetch(order_id)
#         except Exception as exc:
#             raise BadRequestError(f"Failed to fetch Razorpay order: {exc}")

#     def fetch_payment(self, payment_id: str) -> dict:
#         try:
#             return self.client.payment.fetch(payment_id)
#         except Exception as exc:
#             raise BadRequestError(f"Failed to fetch Razorpay payment: {exc}")

#     @staticmethod
#     def verify_payment_signature(
#         razorpay_order_id: str,
#         razorpay_payment_id: str,
#         razorpay_signature: str,
#     ) -> bool:
#         if not settings.RAZORPAY_KEY_SECRET:
#             return False
#         expected = hmac.new(
#             settings.RAZORPAY_KEY_SECRET.encode(),
#             f"{razorpay_order_id}|{razorpay_payment_id}".encode(),
#             hashlib.sha256,
#         ).hexdigest()
#         return hmac.compare_digest(expected, razorpay_signature)

#     @staticmethod
#     def verify_webhook_signature(raw_body: bytes, signature: str) -> bool:
#         if not settings.RAZORPAY_WEBHOOK_SECRET:
#             return False
#         expected = hmac.new(
#             settings.RAZORPAY_WEBHOOK_SECRET.encode(),
#             raw_body,
#             hashlib.sha256,
#         ).hexdigest()
#         return hmac.compare_digest(expected, signature)





# app/services/razorpay_service.py
from __future__ import annotations

import hashlib
import hmac
import logging
from decimal import Decimal

import razorpay

from app.core.config import settings
from app.exceptions import BadRequestError

logger = logging.getLogger(__name__)


class RazorpayService:
    def __init__(self):
        if not settings.RAZORPAY_KEY_ID or not settings.RAZORPAY_KEY_SECRET:
            raise BadRequestError("Razorpay keys not configured")
        self.client = razorpay.Client(
            auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
        )

    def create_order(
        self, amount_inr: float, currency: str = "INR", notes: dict | None = None
    ) -> dict:
        paise = int(Decimal(str(amount_inr)) * 100)
        return self.client.order.create({
            "amount": paise,
            "currency": currency,
            "notes": notes or {},
            "payment_capture": 1,
        })

    def fetch_order(self, order_id: str) -> dict:
        return self.client.order.fetch(order_id)

    def fetch_payment(self, payment_id: str) -> dict:
        return self.client.payment.fetch(payment_id)

    def verify_payment_signature(
        self, order_id: str, payment_id: str, signature: str
    ) -> bool:
        body = f"{order_id}|{payment_id}".encode()
        expected = hmac.new(
            settings.RAZORPAY_KEY_SECRET.encode(), body, hashlib.sha256,
        ).hexdigest()
        return hmac.compare_digest(expected, signature)

    @staticmethod
    def verify_webhook_signature(raw_body: bytes, signature: str) -> bool:
        if not settings.RAZORPAY_WEBHOOK_SECRET:
            return False
        expected = hmac.new(
            settings.RAZORPAY_WEBHOOK_SECRET.encode(), raw_body, hashlib.sha256,
        ).hexdigest()
        return hmac.compare_digest(expected, signature)