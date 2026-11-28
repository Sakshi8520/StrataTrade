from fastapi import FastAPI,Depends,Request,HTTPException
from security import get_current_user
from sqlalchemy.orm import Session
from database import get_db
from typing import Annotated
from sqlalchemy import select
from models import Wallet,Ledger,Transaction
from schemas import DepositRequest,WithdrawalRequest,TransactionResponse,LedgerResponse
from datetime import datetime
from enums import TransactionType,TransactionStatus, LedgerEntryType

app = FastAPI()

@app.get("/test-auth")
def test_auth(request:Request,user_id:int=Depends(get_current_user)): 
	print("Cookies:",request.cookies)
	return {"authenticated_user_id":user_id}

@app.post("/wallet")
def create_wallet(db:Annotated[Session,Depends(get_db)],user_id:int=Depends(get_current_user)):
	stmt = select(Wallet).where(
		Wallet.user_id == user_id)
	existing_wallet = db.execute(stmt).scalar_one_or_none()
	if existing_wallet:
		raise HTTPException(status_code=409,detail="Wallet already exists")
	new_wallet = Wallet(
		balance=0,  
		user_id=user_id)
	try:
		db.add(new_wallet)
		db.commit()
		db.refresh(new_wallet)
	except Exception:
		db.rollback()
		raise
	return {
"id": new_wallet.id,
"balance":new_wallet.balance}

@app.post("/deposit")
def deposit(request:DepositRequest,db:Annotated[Session,Depends(get_db)],user_id:int=Depends(get_current_user)):
	amount = request.amount
	if amount <= 0:
		raise HTTPException(status_code=400,detail="Deposit amount must be greater than zero")
	with db.begin():
		stmt = select(Wallet).where(Wallet.user_id==user_id).with_for_update()
		wallet = db.execute(stmt).scalar_one_or_none()
		if wallet is None:
			raise HTTPException(status_code=404,detail="Wallet not found")
		wallet.balance = wallet.balance+amount
		new_transaction = Transaction(wallet=wallet, 
			amount=amount,
			transaction_type=TransactionType.deposit,
			status=TransactionStatus.completed)
		db.add(new_transaction)
		new_ledger = Ledger(wallet=wallet,
			transaction=new_transaction,
			amount=amount,
			entry_type=LedgerEntryType.credit)
		db.add(new_ledger)
	return {"message": "Deposit successfull",
"wallet_id":wallet.id,
"balance": wallet.balance,
"transaction_id":new_transaction.id}

@app.post("/withdraw")
def withdraw(request:WithdrawalRequest,db:Annotated[Session,Depends(get_db)],user_id:int=Depends(get_current_user)):
	amount = request.amount
	if amount <= 0:
		raise HTTPException(status_code=400,detail="Withdrawal amount should be greater than zero")
	with db.begin():
		stmt = select(Wallet).where(Wallet.user_id==user_id).with_for_update()
		wallet = db.execute(stmt).scalar_one_or_none()
		if wallet is None:
			raise HTTPException(status_code=404,detail="Wallet not found")
		if wallet.balance < amount:
			raise HTTPException(status_code=400,detail="Wallet balance cannot be less than withdrawal amount")
		wallet.balance = wallet.balance - amount
		new_transaction = Transaction(wallet=wallet,
			amount=amount,
			transaction_type=TransactionType.withdrawal,
			status=TransactionStatus.completed)
		db.add(new_transaction)
		new_ledger = Ledger(wallet=wallet,
			transaction=new_transaction,
			amount=amount,
			entry_type=LedgerEntryType.debit)
		db.add(new_ledger)
	return{"message":"Withdrawal successful",
"transaction_id":new_transaction.id,
"balance":wallet.balance}


@app.get("/balance")
def balance(db:Annotated[Session,Depends(get_db)],user_id:int=Depends(get_current_user)):
	stmt = select(Wallet).where(Wallet.user_id==user_id)
	wallet = db.execute(stmt).scalar_one_or_none()
	if wallet is None:
		raise HTTPException(status_code=404,detail="Wallet not found")
	return {"wallet_id":wallet.id,
"balance":wallet.balance}


@app.get("/transaction_history",response_model=list[TransactionResponse])
def transaction_history(db:Annotated[Session,Depends(get_db)],user_id:int=Depends(get_current_user)):
	stmt = select(Wallet).where(Wallet.user_id==user_id).order_by(Transaction.created_at.desc())
	wallet = db.execute(stmt).scalars().all()
	if wallet is None:
		raise HTTPException(status_code=404,detail="Wallet not found")
	transactions = wallet.transactions 
	result = []
	for transaction in transactions:
		result.append({
			"id":transaction.id,
			"amount":transaction.amount,
			"transaction_type":transaction.transaction_type,
			"status":transaction.status,
			"created_at":transaction.created_at
			})
	return result 

@app.get("/ledger",response_model=list[LedgerResponse])
def ledger(db:Annotated[Session,Depends(get_db)],user_id:int=Depends(get_current_user)):
	stmt = select(Wallet).where(Wallet.user_id==user_id).order_by(Ledger.created_at.desc())
	wallet = db.execute(stmt).scalars().all()
	if wallet is None:
		raise HTTPException(status_code=404,detail="Wallet not found")
	ledger_entries = wallet.ledger_entries
	result = []
	for ledger_entry in ledger_entries:
		result.append({
			"id":ledger_entry.id,
			"amount":ledger_entry.amount,
			"entry_type":ledger_entry.entry_type,
			"created_at":ledger_entry.created_at,
			"transaction_id":ledger_entry.transaction_id
			})
	return result