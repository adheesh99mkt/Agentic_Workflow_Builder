from backend.models.db_class import SessionType, SessionStatus

print("Testing enum values:")
print(f"SessionType.creation: {SessionType.creation}")
print(f"SessionType.creation (str): {str(SessionType.creation)}")
print(f"SessionType.creation.value: {SessionType.creation.value}")

print(f"SessionStatus.active: {SessionStatus.active}")
print(f"SessionStatus.active (str): {str(SessionStatus.active)}")
print(f"SessionStatus.active.value: {SessionStatus.active.value}")