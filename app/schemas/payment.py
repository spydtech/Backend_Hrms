# # app/schemas/payment.py
# from pydantic import BaseModel, Field


# class VerifyPaymentRequest(BaseModel):
#     razorpay_order_id: str = Field(..., min_length=5)
#     razorpay_payment_id: str = Field(..., min_length=5)
#     razorpay_signature: str = Field(..., min_length=10)


# class CreateOrderResponse(BaseModel):
#     order_id: str
#     amount: int
#     currency: str
#     key_id: str
#     plan_id: int
#     company_id: int





# app/schemas/payment.py
from pydantic import BaseModel


class VerifyPaymentRequest(BaseModel):
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str