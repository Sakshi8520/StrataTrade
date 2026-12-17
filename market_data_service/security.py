from config import settings
import jwt
from fastapi import WebSocket,WebSocketDisconnect,WebSocketException,status

def verify_access_token(token:str)->int:
    payload = jwt.decode(token,settings.JWT_SECRET_KEY,algorithms=[settings.JWT_ALGORITHM])
    if not payload.get("sub") or not payload.get("jti"):
        raise jwt.InvalidTokenError()
    user_id = int(payload["sub"])
    jti = payload["jti"]
    return user_id

async def websocket_authorization(websocket:WebSocket)->int:
    print("AUTH DEPENDENCY EntERED",flush=True)
    token = None
    authorization = websocket.headers.get("authorization")
    if authorization and authorization.startswith("Bearer "):
        token = authorization.split(" ",1)[1]
    if not token:
        token = websocket.cookies.get("access_token")
    if not token:
        raise WebSocketException(code=status.WS_1008_POLICY_VIOLATION,reason="Missing token")
    try:
        user_id = verify_access_token(token)
        print("JWT ACCEPTED. USER:",user_id)
        return user_id
    except (jwt.InvalidTokenError,ValueError) as e:
        print("JWT REJECTEd:",type(e).__name__,str(e))
        raise WebSocketException(code=status.WS_1008_POLICY_VIOLATION,reason="Invalid or expired token")