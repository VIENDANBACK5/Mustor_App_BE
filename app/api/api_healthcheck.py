from fastapi import APIRouter

from app.schemas.sche_response import BaseResponse

router = APIRouter(prefix=f"/health-check")


@router.get("", response_model=BaseResponse, include_in_schema=False)
async def get():
    """Health check endpoint - used by Docker healthcheck (excluded from docs to reduce noise)"""
    return BaseResponse(http_code=200, message="OK")
