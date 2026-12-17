import os
import time 
import uuid
import jwt

secret = os.environ["JWT_SECRET_KEY"]
algorithm = os.getenv("JWT_ALGORITHM","HS256")

payload = {"sub": "1",
"jti":str(uuid.uuid4()),
"exp":int(time.time())+300}

token = jwt.encode(payload,secret,algorithm=algorithm)
print("VALID TOKEN:")
print(token)

invalid_token = token[:-1] + ("a" if token[-1] != "a" else "b")
print("\nINVALID TOKEN:")
print(invalid_token)