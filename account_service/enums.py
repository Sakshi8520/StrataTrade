from enum import Enum

class LedgerEntryType(str,Enum):
	credit = "credit"
	debit = "debit"

class TransactionType(str,Enum):
	deposit = "deposit"
	withdrawal = "withdrawal"

class TransactionStatus(str,Enum):
	pending = "pending"
	completed = "completed"
	failed = "failed"