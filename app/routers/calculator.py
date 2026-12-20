from fastapi import APIRouter, Depends

from app.deps import get_current_user
from app.models import User
from app.schemas import LumpSumRequest, SipRequest
from app.services import calculator_service

router = APIRouter(prefix="/api/calculator", tags=["Calculators"])


@router.post("/lump-sum")
def lump_sum(data: LumpSumRequest, user: User = Depends(get_current_user)):
    return calculator_service.lump_sum(data.principal, data.annual_rate_percent, data.years)


@router.post("/sip")
def sip(data: SipRequest, user: User = Depends(get_current_user)):
    return calculator_service.sip(data.monthly_amount, data.annual_rate_percent, data.years)
