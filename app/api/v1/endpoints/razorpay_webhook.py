# # app/api/v1/razorpay_webhook.py
# import json
# import logging

# from fastapi import APIRouter, Request

# from app.db.session import SessionLocal
# from app.services.payment_service import PaymentService
# from app.services.razorpay_service import RazorpayService

# logger = logging.getLogger(__name__)
# router = APIRouter(prefix="/webhooks", tags=["webhooks"])


# @router.post("/razorpay")
# async def razorpay_webhook(request: Request):
#     raw = await request.body()
#     signature = request.headers.get("X-Razorpay-Signature", "")

#     if not RazorpayService.verify_webhook_signature(raw, signature):
#         logger.warning("Razorpay webhook signature invalid")
#         return {"ok": False}, 400

#     event = json.loads(raw.decode())
#     if event.get("event") != "payment.captured":
#         return {"ok": True}

#     payment_entity = event["payload"]["payment"]["entity"]
#     notes = payment_entity.get("notes") or {}
#     invoice_id = notes.get("invoice_id")
#     if not invoice_id:
#         return {"ok": True}

#     async with SessionLocal() as session:
#         await PaymentService(session).apply_successful_payment(
#             invoice_id=int(invoice_id),
#             razorpay_order_id=payment_entity.get("order_id"),
#             razorpay_payment_id=payment_entity.get("id"),
#         )
#         await session.commit()

#     return {"ok": True}




# app/api/v1/razorpay_webhook.py
import json
import logging

from fastapi import APIRouter, Request

from app.db.session import SessionLocal
from app.services.payment_service import PaymentService
from app.services.razorpay_service import RazorpayService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.post("/razorpay")
async def razorpay_webhook(request: Request):
    raw = await request.body()
    sig = request.headers.get("X-Razorpay-Signature", "")
    if not RazorpayService.verify_webhook_signature(raw, sig):
        return {"ok": False}, 400

    event = json.loads(raw.decode())
    event_name = event.get("event")
    if event_name not in ("payment.captured", "order.paid"):
        return {"ok": True}

    try:
        entity = event["payload"]["payment"]["entity"]
    except (KeyError, TypeError):
        return {"ok": True}

    invoice_id = (entity.get("notes") or {}).get("invoice_id")
    if not invoice_id:
        return {"ok": True}

    async with SessionLocal() as session:
        try:
            await PaymentService(session).apply_successful_payment(
                invoice_id=int(invoice_id),
                razorpay_order_id=entity.get("order_id"),
                razorpay_payment_id=entity.get("id"),
                razorpay_signature=sig,
                metadata={"source": "webhook", "event": event_name},
            )
            await session.commit()
        except Exception as exc:
            await session.rollback()
            logger.exception("Webhook payment failed: %s", exc)
            return {"ok": False}, 500

    return {"ok": True}