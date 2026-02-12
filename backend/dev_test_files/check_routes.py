from main import app
from fastapi.routing import APIRoute

print("--- REGISTERED ROUTES ---")
for route in app.routes:
    if isinstance(route, APIRoute):
        print(f"[{route.methods}] {route.path}")
