from fastapi import APIRouter

from app.api.v1.endpoints import server_applications


api_router = APIRouter()

api_router.include_router(
    server_applications.router,
    prefix="/server-applications",
    tags=["Server Applications"],
)

