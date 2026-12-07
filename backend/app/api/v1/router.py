from fastapi import APIRouter

from app.api.v1.auth import router as auth_router
from app.api.v1.bookings import router as bookings_router
from app.api.v1.health import router as health_router
from app.api.v1.routes import router as routes_router
from app.api.v1.search import router as search_router
from app.api.v1.services import router as services_router
from app.api.v1.stations import router as stations_router
from app.api.v1.trains import router as trains_router

api_router = APIRouter()
api_router.include_router(health_router, tags=["health"])
api_router.include_router(auth_router)
api_router.include_router(bookings_router)
api_router.include_router(stations_router)
api_router.include_router(trains_router)
api_router.include_router(routes_router)
api_router.include_router(search_router)
api_router.include_router(services_router)
