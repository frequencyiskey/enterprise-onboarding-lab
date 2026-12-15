
# Import FastAPI to create our API and HTTPException to return HTTP errors.
from fastapi import FastAPI, HTTPException

# Import BaseModel to define the structure of incoming data.
# EmailStr automatically checks that email addresses have a valid format.
from pydantic import BaseModel, EmailStr

# Import date so we can validate employee start dates.
from datetime import date

# Import Dict to describe the type of our employee storage dictionary.
from typing import Dict


# Create our FastAPI application.
# The title and version appear in the automatic API documentation.
app = FastAPI(title="Mock HR API", version="1.0.0")


# Temporary storage for employee records.
# The employee ID will be the dictionary key, and employee details the value.
# Note: this data is held in memory and disappears when the application restarts.
employees: Dict[str, dict] = {}


# Define the structure that every new employee record must follow.
# Pydantic uses these fields to validate incoming API requests.
class Employee(BaseModel):
    employeeId: str
    firstName: str
    lastName: str
    email: EmailStr
    department: str
    role: str
    startDate: date
    managerEmail: EmailStr


# HEALTH CHECK ENDPOINT
# This allows us to check whether the API is running.
# GET requests to /health will execute the function below.
@app.get("/health")
def health():
    # Return a simple confirmation that the API is operational.
    return {"status": "ok"}


# CREATE EMPLOYEE ENDPOINT
# This endpoint accepts a new employee record.
# POST requests to /employees will execute this function.
@app.post("/employees")
def create_employee(employee: Employee):

    # Check whether an employee with this ID already exists.
    # We don't want to create duplicate employee records.
    if employee.employeeId in employees:

        # Return HTTP 409 Conflict if the employee already exists.
        raise HTTPException(
            status_code=409,
            detail="Employee already exists"
        )

    # Convert the validated employee data into a standard Python dictionary.
    # mode="json" converts fields such as dates into JSON-compatible values.
    record = employee.model_dump(mode="json")

    # Save the employee record in our temporary dictionary.
    # The employee ID is used as the unique key.
    employees[employee.employeeId] = record

    # Return a success response containing the newly created employee.
    return {"created": True, "employee": record}


# GET EMPLOYEE ENDPOINT
# This endpoint retrieves an existing employee using their employee ID.
# For example: GET /employees/EMP-1001
@app.get("/employees/{employee_id}")
def get_employee(employee_id: str):

    # Check whether the requested employee ID exists in our storage.
    if employee_id not in employees:

        # Return HTTP 404 Not Found if no matching employee exists.
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    # Return the employee record if it exists.
    return employees[employee_id]