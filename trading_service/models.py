from sqlalchemy import String,Integer,ForeignKey,DateTime
from sqlalchemy.orm import Mapped, mapped_column,relationship
from database import Base
from sqlalchemy.sql import func
from datetime import datetime 
from sqlalchemy import CheckConstraint
from sqlalchemy import Enum as SQLAlchemyEnum

class Orders(Base):
	__tablename__ = "orders"
	__tableargs__ = (CheckConstraint("side IN ('BUY','SELL')",name="check_side"),
		CheckConstraint("order_type IN ('MARKET','LIMIT')",name="check_order_type"),
		CheckConstraint("status IN ('pending','partially filled','filled','cancelled','rejected')",name="check_status"),
		CheckConstraint("quantity > 0",name="check_quantity"))
	id : Mapped[int] = mapped_column(primary_key=True)
	user_id : Mapped[int] = mapped_column(Integer,nullabe=False)
	symbol : Mapped[str] = mapped_column(String(10),nullabe=False)
	side : Mapped[OrderSide] = mapped_column(SQLAlchemyEnum(OrderSide),nullabe=False)
	order_type = Mapped[OrderType] = mapped_column(SQLAlchemyEnum(OrderType),nullabe=False)
	quantity = Mapped[int] = mapped_column(Integer,nullabe=False)
	filed_quantity = Mapped[int] = mapped_column(Integer,nullable=False,default=0)
	limit_price = Mapped[int | None] = mapped_column(Integer)
	status = Mapped[str] = mapped_column(String(10),nullabe=False)
	created_at : Mapped[datetime] = mapped_column(DateTime(timezone=True,server_default=func.now(),nullabe=False))