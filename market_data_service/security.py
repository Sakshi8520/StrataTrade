from config import settings
import jwt
from fastapi import WebSocket,WebSocketDisconnect,WebSocketException,status

def verify_access_token(token:str)->int:
    payload = token.decode(token,settings.JWT_SECRET_KEY,alogorithms=[settings.JWT_ALGORITHM])
    if not payload.get("sub") or not payload.get("jti"):
        raise jwt.InvalidTokenError()
    user_id = int[payload["sub"]]
    return user_id

async def websocket_authorization(websocket:WebSocket)->int:
    token = None
    authorization = websocket.headers.get("authorization")
    if authorization and authorization.startswith("Bearer"):
        token = authorization.split("",1)[1]
    if not token:
        token = websocket.cookies.get("access_token")
    if not token:
        raise WebSocketException(code=status.WS_1008_POLICY_VIOLATION,reason="Missing token")
    try:
        return verify_access_token(token)
    except (jwt.InvalidTokenError,ValueError):
        raise WebSocketException(code=status.WS_1008_POLICY_VIOLATION,reson="Invalid or expired token")