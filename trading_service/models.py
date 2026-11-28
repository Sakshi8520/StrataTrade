from sqlalchemy import String,Integer,ForeignKey,DateTime
from sqlalchemy.orm import Mapped, mapped_column,relationship
from database import Base
from sqlalchemy.sql import func
from datetime import datetime 
from sqlalchemy import CheckConstraint
from sqlalchemy import Enum as SQLAlchemyEnum
from enums import OrderSide, OrderType, OrderStatus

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