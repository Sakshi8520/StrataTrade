from fastapi import FastAPI,Depends,Request,HTTPException
from sqlalchemy.orm import Session
from database import get_db
from typing import Annotated
from sqlalchemy import select
from datetime import datetime 
from security import get_current_user
from schemas import PlaceOrder 

app = FastAPI()