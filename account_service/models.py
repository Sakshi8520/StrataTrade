from sqlalchemy import String,Integer,ForeignKey,DateTime
from sqlalchemy.orm import Mapped, mapped_column,relationship
from database import Base
from sqlalchemy.sql import func
from datetime import datetime 
from sqlalchemy import CheckConstraint
from sqlalchemy import Enum as SQLAlchemyEnum

class Wallet(Base):  
	__tablename__ = "wallet"
	__table_args__ = (CheckConstraint("balance >= 0",name="check_wallet_balance"),)
	id : Mapped[int] = mapped_column(primary_key=True)
	balance : Mapped[int] = mapped_column(Integer,default=0,server_default="0",nullable=False)
	user_id : Mapped[int] = mapped_column(Integer,unique=True,nullable=False)
	ledger_entries : Mapped[list["Ledger"]] = relationship(back_populates="wallet")
	transactions : Mapped[list["Transaction"]] = relationship(back_populates="wallet")

class Ledger(Base):
	__tablename__ = "ledger"
	__table_args__= (CheckConstraint("amount > 0",name="check_ledger_amount"),
		CheckConstraint("entry_type IN ('credit','debit')",name="check_ledger_entry_type"),)
	id : Mapped[int] = mapped_column(primary_key=True)
	wallet_id : Mapped[int] = mapped_column(ForeignKey("wallet.id"),nullable=False)
	amount : Mapped[int] = mapped_column(Integer,nullable=False)
	entry_type: Mapped[LedgerEntryType] = mapped_column(SQLAlchemyEnum(LedgerEntryType),nullable=False)
	created_at : Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now(),nullable=False)
	wallet : Mapped["Wallet"] = relationship(back_populates="ledger_entries")
	transaction_id : Mapped[int] = mapped_column(ForeignKey("transactions.id"),nullable=False,unique=True)
	transaction: Mapped["Transaction"] = relationship(back_populates="ledger_entry")

class Transaction(Base):
	__tablename__  = "transactions"
	__table_args__ = (CheckConstraint("amount > 0",name="check_transaction_amount"),
		CheckConstraint("transaction_type IN ('deposit','withdrawal')",name="check_transaction_type"),
		CheckConstraint("status IN ('pending','completed','failed')",name="check_transaction_status"),)
	id : Mapped[int] = mapped_column(primary_key=True)
	wallet_id : Mapped[int] = mapped_column(ForeignKey("wallet.id"),nullable=False)
	amount : Mapped[int] = mapped_column(Integer,nullable=False)
	transaction_type: Mapped[TransactionType] = mapped_column(SQLAlchemyEnum(TransactionType),nullable=False)
	status : Mapped[TransactionStatus] = mapped_column(SQLAlchemyEnum(TransactionStatus),nullable=False)
	created_at : Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now(),nullable=False)
	wallet : Mapped["Wallet"] = relationship(back_populates="transactions")
	ledger_entry : Mapped["Ledger"] = relationship(back_populates="transaction")
	