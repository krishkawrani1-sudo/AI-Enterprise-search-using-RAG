from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from auth.jwt_handler import decode_token

security = HTTPBearer()

def require_role(allowed_roles: list):
    def role_checker(
        credentials: HTTPAuthorizationCredentials = Depends(security)
    ):
        token = credentials.credentials
        payload = decode_token(token)

        if not payload:
            raise HTTPException(status_code=401, detail="Invalid or expired token")

        user_role = payload.get("role")
        if user_role not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail=f"Access denied. Required roles: {allowed_roles}"
            )

        return payload  # returns full user info

    return role_checker