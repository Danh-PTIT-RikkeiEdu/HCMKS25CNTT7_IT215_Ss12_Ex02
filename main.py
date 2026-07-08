from fastapi import FastAPI, status, Depends, HTTPException  # thêm Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session  # thêm Session

DATABASE_URL = "mysql+pymysql://root:1234@localhost:3306/shop_db"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

class CustomerModel(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False)
    phone = Column(String(20), nullable=False)
    address = Column(String(255), nullable=False)

class CustomerUpdate(BaseModel):
    full_name: str
    phone: str
    address: str

app = FastAPI()

Base.metadata.create_all(bind=engine)  # Tự động tạo bảng, nếu có rồi thì bỏ qua

# Hàm Dependency quản lý Session an toàn
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.put("/customers/{customer_id}")
def update_customer(
    customer_id: int,
    customer_update: CustomerUpdate,
    db: Session = Depends(get_db)  # Lấy session qua Dependency Injection
):
    # Tìm khách hàng theo id
    customer = db.query(CustomerModel).filter(
        CustomerModel.id == customer_id
    ).first()

    # Nếu không tồn tại -> trả về lỗi 404 chuẩn, không lộ Stack Trace
    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )

    # Cập nhật dữ liệu mới vào object Python
    customer.full_name = customer_update.full_name
    customer.phone = customer_update.phone
    customer.address = customer_update.address

    db.commit()          # Lưu thay đổi thật vào MySQL
    db.refresh(customer)  # Lấy lại dữ liệu mới nhất từ DB

    return {
        "message": "Customer updated successfully",
        "data": {
            "id": customer.id,
            "full_name": customer.full_name,
            "phone": customer.phone,
            "address": customer.address
        }
    }