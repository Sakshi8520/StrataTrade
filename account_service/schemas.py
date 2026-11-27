from pydantic import BaseModel
from datetime import datetime
from enums import TransactionType,TransactionStatus,LedgerEntryType

class WalletResponse(BaseModel):
	pass 

class DepositRequest(BaseModel):
	amount : int

class WithdrawalRequest(BaseModel):
	amount : int

class BalanceRetrieval(BaseModel):
	pass

class TransactionResponse(BaseModel):
	id:int
	amount:int
	transaction_type:TransactionType
	status:TransactionStatus
	created_at:datetime

class LedgerResponse(BaseModel):
	id:int
	amount:int
	entry_type:LedgerEntryType
	created_at:datetime
	transaction_id:int