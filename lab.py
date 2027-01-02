import uuid
import time

from fastapi import FastAPI, HTTPException, Header, Depends, Request
from pydantic import BaseModel
from rules import block

app = FastAPI()

class RequestBody(BaseModel):
    text: str

class FireWallDecision(BaseModel):
    allowed: bool
    reason: str | None = None
    request_id: str | None = None

def get_request_id(x_request_id: str | None = Header(default=None)) -> str:
    return x_request_id or str(uuid.uuid4())

@app.middleware("http")
async def check_time_between_checks(request: Request, call_next):
    start_time = time.perf_counter()
    response = await call_next(request)
    elapsed_time = (time.perf_counter() - start_time)*1000
    response.headers["X-Elapsed-Time"] = f"{elapsed_time:.2f}"
    return response

@app.get("/")
def root():
    return {"Status": "Server is running"}

@app.post("/check_blocked", response_model=FireWallDecision)
def check_blocked(prompt: RequestBody, request_id: str = Depends(get_request_id)) -> FireWallDecision:
    decision = block(prompt.text)
    if not decision.allow:
        raise HTTPException(status_code=403, detail={"allowed": False, "message": decision.reason, "rule_id": decision.rule_id, "request_id": request_id}, headers={"X-Request-ID": request_id})
    return FireWallDecision(allowed=True, reason=None, request_id=request_id)
