from sqlalchemy import String,Integer,ForeignKey,DateTime
from sqlalchemy.orm import Mapped, mapped_column,relationship
from database import Base
from sqlalchemy.sql import func
from datetime import datetime 
from sqlalchemy import CheckConstraint
from sqlalchemy import Enum as SQLAlchemyEnum
from enums import OrderSide, OrderType, OrderStatus
from sqlalchemy.orm import relationship

class Orders(Base):
	__tablename__ = "orders"
	__table_args__ = (CheckConstraint('quantity > 0',name='check_quantity'),)
	id : Mapped[int] = mapped_column(primary_key=True)
	user_id : Mapped[int] = mapped_column(Integer,nullable=False)
	symbol : Mapped[str] = mapped_column(String(10),nullable=False)
	side : Mapped[OrderSide] = mapped_column(SQLAlchemyEnum(OrderSide),nullable=False)
	order_type : Mapped[OrderType] = mapped_column(SQLAlchemyEnum(OrderType),nullable=False)
	quantity : Mapped[int] = mapped_column(Integer,nullable=False)
	filled_quantity : Mapped[int] = mapped_column(Integer,nullable=False,default=0)
	limit_price : Mapped[int | None] = mapped_column(Integer)
	status : Mapped[OrderStatus] = mapped_column(SQLAlchemyEnum(OrderStatus),nullable=False)
	created_at : Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now(),nullable=False)
	trades : Mapped[list["Trades"]] = relationship(back_populates="orders")

class Trades(Base):
	__tablename__ = "trades"
	__table_args__ = (CheckConstraint('executed_quantity > 0',name='check_executed_quantity'),
		CheckConstraint('execution_price > 0',name='check_execution_price'))
	id : Mapped[int] = mapped_column(primary_key=True)
	order_id : Mapped[int] = mapped_column(Integer,ForeignKey("orders.id"),nullable=False)
	executed_quantity : Mapped[int] = mapped_column(Integer,nullable=False)
	execution_price : Mapped[int] = mapped_column(Integer,nullable=False)
	trade_value : Mapped[int] = mapped_column(Integer,nullable=False)
	created_at : Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now(),nullable=False)
	orders : Mapped["Orders"] = relationship(back_populates="trades")