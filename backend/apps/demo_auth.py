"""A simulated login response for training; it does not authorize requests."""

from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, StringConstraints

from errors import ErrorResponse

router = APIRouter(prefix="/auth", tags=["training-auth"])
DEMO_CODE = "farm-demo"
DEMO_TOKEN = "farm-training-fake-token"


class DemoLogin(BaseModel):
    model_config = ConfigDict(extra="forbid")
    code: Annotated[str, StringConstraints(strict=True, min_length=1, max_length=64)]


class DemoLoginResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"


@router.post(
    "/login",
    response_model=DemoLoginResponse,
    responses={401: {"model": ErrorResponse, "description": "The demo code is incorrect."}},
    summary="Simulate a login for training",
    description=(
        "Use the fictional code farm-demo to receive a fixed fake token. "
        "No credentials are stored and the token does not grant access."
    ),
)
def login(body: DemoLogin):
    if body.code != DEMO_CODE:
        raise HTTPException(status_code=401, detail="Invalid demo code")
    return DemoLoginResponse(access_token=DEMO_TOKEN)
