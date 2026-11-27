from fastapi import Request,HTTPException,Depends
from config import settings
from sqlalchemy.orm import Session
import jwt
from typing import Annotated
from database import get_db
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(request:Request,credentials:Annotated[HTTPAuthorizationCredentials|None,Depends(bearer_scheme)]):
	token = credentials.credentials if credentials else None
	if not token:
		token = request.cookies.get("access_token")
	print("TOKEN:",repr(token))
		
	if token is None:
		raise HTTPException(status_code=401,detail="Missing token")
	try:
		payload = jwt.decode(token,settings.JWT_SECRET_KEY,algorithms=[settings.JWT_ALGORITHM])
		if not payload.get("sub"):
			raise HTTPException(status_code=401,detail="Invalid token")
		if not payload.get("jti"):
			raise HTTPException(status_code=401,detail="Invalid token")
		user_id = int(payload["sub"])
		return user_id
	except jwt.ExpiredSignatureError:
		raise HTTPException(status_code=401,detail="Token has expired")
	except jwt.InvalidTokenError as e:
		print(type(e).__name__,str(e))
		raise HTTPException(status_code=401,detail="Invalid token")
	
		