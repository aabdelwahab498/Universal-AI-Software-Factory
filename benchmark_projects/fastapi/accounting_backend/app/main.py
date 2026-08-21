import uuid
from typing import List
from fastapi import FastAPI, status
from pydantic import BaseModel

app = FastAPI(title="Accounting System API", version="1.0.0")

class AccountCreate(BaseModel):
    account_number: str
    account_name: str
    account_type: str

class AccountResponse(BaseModel):
    id: str
    account_number: str
    account_name: str
    account_type: str

accounts_db = []

@app.get("/health")
def health():
    return {"status": "Healthy", "service": "Accounting System API"}

@app.get("/api/v1/accounts", response_model=List[AccountResponse])
def get_accounts():
    return accounts_db

@app.post("/api/v1/accounts", response_model=AccountResponse, status_code=status.HTTP_201_CREATED)
def create_account(acc: AccountCreate):
    a = {"id": str(uuid.uuid4()), "account_number": acc.account_number, "account_name": acc.account_name, "account_type": acc.account_type}
    accounts_db.append(a)
    return a
