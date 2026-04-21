from pydantic import BaseModel

# uncomment to break the *_models architecture rule
from custom_core import date_util


class Customer(BaseModel):
    customer_id: str
    name: str
    created_at: str
