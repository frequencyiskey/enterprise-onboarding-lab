
import logging
from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel, EmailStr
from datetime import date
from typing import Dict, Optional

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger("hr-api")

app = FastAPI(title="Mock HR API", version="1.1.0")

employees: Dict[str, dict] = {}


class Employee(BaseModel):
    employeeId: str
    firstName: str
    lastName: str
    email: EmailStr
    department: str
    role: str
    startDate: date
    managerEmail: EmailStr


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/employees")
def create_employee(
    employee: Employee,
    x_correlation_id: Optional[str] = Header(default=None)
):
    correlation_id = x_correlation_id or "missing"

    if employee.employeeId in employees:
        logger.warning(
            "ONBOARDING | correlation_id=%s | employee_id=%s | action=duplicate | status=409",
            correlation_id,
            employee.employeeId
        )
        raise HTTPException(status_code=409, detail="Employee already exists")

    record = employee.model_dump(mode="json")
    employees[employee.employeeId] = record

    logger.info(
        "ONBOARDING | correlation_id=%s | employee_id=%s | action=create | status=200",
        correlation_id,
        employee.employeeId
    )

    return {"created": True, "employee": record}


@app.get("/employees/{employee_id}")
def get_employee(employee_id: str):
    if employee_id not in employees:
        raise HTTPException(status_code=404, detail="Employee not found")

    return employees[employee_id]
