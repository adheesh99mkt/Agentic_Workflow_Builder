from fastapi import APIRouter

# 1. ALWAYS define the router object BEFORE importing submodules
api_router = APIRouter(prefix="/api/v1")

# 2. Perform imports from sub-modules. 
# Make sure these sub-modules (like administration.router) 
# DO NOT try to import "api_router" from this file.
from .administration import administration_router
from .developer import developer_router
from .home import home_router
from .profile import profile_router
from .settings import settings_router
from .studio import studio_router

# 3. Include them
api_router.include_router(administration_router)
api_router.include_router(developer_router)
api_router.include_router(home_router)
api_router.include_router(profile_router)
api_router.include_router(settings_router)
api_router.include_router(studio_router)




__all__ = ['api_router']