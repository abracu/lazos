from .auth import router as auth_router
from .pets import router as pets_router
from .scans import router as scans_router
from .friendships import router as friendships_router
from .medical_records import router as medical_records_router
from .appointments import router as appointments_router

__all__ = [
    "auth_router", "pets_router", "scans_router",
    "friendships_router", "medical_records_router", "appointments_router",
]
