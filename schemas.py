from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=100)]
Age = Annotated[int, Field(ge=0, le=120)]
Price = Annotated[float, Field(gt=0, allow_inf_nan=False)]
PositiveInt = Annotated[int, Field(gt=0, le=2**63 - 1)]


class InputModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class UpdateModel(InputModel):
    @field_validator("*", mode="before", check_fields=False)
    @classmethod
    def reject_explicit_null(cls, value):
        if value is None:
            raise ValueError("Поле можно пропустить, но нельзя передать null")
        return value


class ResponseModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class UserCreate(InputModel):
    name: Name
    age: Age


class UserUpdate(UpdateModel):
    name: Name | None = None
    age: Age | None = None


class UserResponse(ResponseModel):
    id: int
    name: str
    age: int


class ProductCreate(InputModel):
    name: Name
    price: Price


class ProductUpdate(UpdateModel):
    name: Name | None = None
    price: Price | None = None


class ProductResponse(ResponseModel):
    id: int
    name: str
    price: float


class OrderItemCreate(InputModel):
    product_id: PositiveInt
    quantity: PositiveInt


class OrderItemResponse(ResponseModel):
    id: int
    product_id: int
    quantity: int


Items = Annotated[list[OrderItemCreate], Field(min_length=1)]


class OrderCreate(InputModel):
    user_id: PositiveInt
    items: Items


class OrderUpdate(UpdateModel):
    user_id: PositiveInt | None = None
    items: Items | None = None


class OrderResponse(ResponseModel):
    id: int
    user_id: int
    items: list[OrderItemResponse]
