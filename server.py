
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="Banking API",
    description="A demonstration banking API",
    version="1.0.0"
)

# In-memory database
accounts = {
    1001: {
        "account_id": 1001,
        "name": "Rahul",
        "balance": 50000.0
    },
    1002: {
        "account_id": 1002,
        "name": "Amit",
        "balance": 75000.0
    }
}


# Request models
class AccountCreate(BaseModel):
    account_id: int
    name: str = Field(min_length=1)
    initial_balance: float = Field(ge=0)


class MoneyRequest(BaseModel):
    amount: float = Field(gt=0)


class TransferRequest(BaseModel):
    from_account: int
    to_account: int
    amount: float = Field(gt=0)


# 1. Root endpoint
@app.get("/")
def home():
    return {"message": "Banking API is running"}


# 2. Retrieve all accounts
@app.get("/accounts")
def get_accounts():
    return list(accounts.values())


# 3. Retrieve a particular account
@app.get("/accounts/{account_id}")
def get_account(account_id: int):

    if account_id not in accounts:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    return accounts[account_id]


# 4. Create an account
@app.post("/accounts", status_code=201)
def create_account(data: AccountCreate):

    if data.account_id in accounts:
        raise HTTPException(
            status_code=409,
            detail="Account already exists"
        )

    account = {
        "account_id": data.account_id,
        "name": data.name,
        "balance": data.initial_balance
    }

    accounts[data.account_id] = account

    return account

@app.delete("/accounts/{account_id}")
def delete_account(account_id: int):

    if account_id not in accounts:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    deleted_account = accounts.pop(account_id)

    return {
        "message": "Account deleted successfully",
        "deleted_account": deleted_account
    }

# 5. Deposit money
@app.post("/accounts/{account_id}/deposit")
def deposit(account_id: int, data: MoneyRequest):

    if account_id not in accounts:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    accounts[account_id]["balance"] += data.amount

    return {
        "message": "Deposit successful",
        "account": accounts[account_id]
    }


# 6. Withdraw money
@app.post("/accounts/{account_id}/withdraw")
def withdraw(account_id: int, data: MoneyRequest):

    if account_id not in accounts:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    if accounts[account_id]["balance"] < data.amount:
        raise HTTPException(
            status_code=400,
            detail="Insufficient balance"
        )

    accounts[account_id]["balance"] -= data.amount

    return {
        "message": "Withdrawal successful",
        "account": accounts[account_id]
    }


# 7. Transfer money
@app.post("/transfer")
def transfer(data: TransferRequest):

    source = data.from_account
    destination = data.to_account

    if source == destination:
        raise HTTPException(
            status_code=400,
            detail="Cannot transfer to the same account"
        )

    if source not in accounts or destination not in accounts:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    if accounts[source]["balance"] < data.amount:
        raise HTTPException(
            status_code=400,
            detail="Insufficient balance"
        )

    accounts[source]["balance"] -= data.amount
    accounts[destination]["balance"] += data.amount

    return {
        "message": "Transfer successful",
        "amount": data.amount,
        "from_account": source,
        "to_account": destination
    }

