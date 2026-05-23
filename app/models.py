from sqlalchemy import Column, Integer, String, Float
from app.database import Base

class Product(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    count = Column(Integer, nullable=False, default=0)
    # Задание 9.1: поле description добавится в миграции 2, 
    # но для корректной работы автогенерации Alembic укажем его сразу с default
    description = Column(String, nullable=False, server_default="")