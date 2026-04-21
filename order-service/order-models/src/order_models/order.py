from pydantic import BaseModel

# uncomment to break the *_models architecture rule
from aws_lambda_powertools import Logger


class Order(BaseModel):
    order_id: str
    customer_id: str
    product_id: str
    quantity: int
    price: float
    created_at: str
