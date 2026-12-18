
# ============================================================
# IMPORTS
# ============================================================

# Standard Python logging library.
# Used to record structured events from the HR API, such as
# successful employee creation and duplicate requests.
import logging

# Used to measure how long an API request takes.
# perf_counter() provides a high-resolution timer suitable
# for measuring elapsed time.
import time

# Date handling for employee start dates.
from datetime import date

# Type hints used to describe the employee store and
# optional HTTP header values.
from typing import Dict, Optional
from urllib import request

# FastAPI components:
# - FastAPI: creates the API application.
# - HTTPException: returns controlled HTTP errors.
# - Header: extracts values from HTTP request headers.
# - Request: provides access to incoming request information.
from fastapi import FastAPI, HTTPException, Header, Request

# Response allows us to return raw Prometheus metrics output
# rather than FastAPI's normal JSON response.
from fastapi.responses import Response

# Pydantic validates incoming employee data.
# EmailStr checks that email fields have a valid email format.
from pydantic import BaseModel, EmailStr

# Prometheus client provides metric types and functionality
# for exposing metrics in a format Prometheus can scrape.
from prometheus_client import (
    Counter,
    Histogram,
    generate_latest,
    CONTENT_TYPE_LATEST
)


# ============================================================
# LOGGING CONFIGURATION
# ============================================================

# Configure the format used for application log messages.
#
# Example:
# 2026-12-17 21:00:00 | INFO | ONBOARDING | correlation_id=ONB-184 ...
#
# Including timestamps and severity levels makes logs easier
# to investigate and correlate with n8n execution history.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

# Create a dedicated logger for this service.
# This makes it easier to identify HR API messages when
# multiple services are running in Docker.
logger = logging.getLogger("hr-api")


# ============================================================
# FASTAPI APPLICATION
# ============================================================

# Create the FastAPI application.
# The title and version appear in the generated API documentation.
app = FastAPI(
    title="Mock HR API",
    version="1.2.0"
)

# Temporary in-memory employee store.
#
# The employee ID is used as the dictionary key to prevent
# duplicate employee records.
#
# IMPORTANT:
# This is suitable for a learning environment only.
# Data is lost when the container restarts.
# A production service would use persistent database storage.
employees: Dict[str, dict] = {}


# ============================================================
# PROMETHEUS METRICS
# ============================================================

# Counter: tracks the total number of HTTP requests received.
#
# Counters only increase; they do not decrease.
# Prometheus can calculate request rates and totals over time.
#
# Labels allow us to break the metric down by:
# - HTTP method (GET, POST, etc.)
# - Endpoint (/employees, /health, etc.)
# - HTTP response status (200, 404, 409, 422, etc.)
HTTP_REQUESTS = Counter(
    "hr_api_requests_total",
    "Total HTTP requests received",
    ["method", "endpoint", "status"]
)

# Histogram: measures how long HTTP requests take.
#
# Unlike a simple average, a histogram records observations
# in buckets. This allows Prometheus to calculate useful
# performance statistics, such as request latency percentiles.
#
# Measurements are recorded in seconds.
HTTP_REQUEST_DURATION = Histogram(
    "hr_api_request_duration_seconds",
    "HTTP request processing duration in seconds",
    ["method", "endpoint"]
)


# ============================================================
# EMPLOYEE DATA MODEL
# ============================================================

# Pydantic model defining the structure of a valid employee.
#
# FastAPI automatically validates incoming JSON against this
# model before calling the create_employee endpoint.
#
# If required fields are missing or incorrectly formatted,
# FastAPI returns HTTP 422 without executing the endpoint.
class Employee(BaseModel):
    employeeId: str
    firstName: str
    lastName: str
    email: EmailStr
    department: str
    role: str
    startDate: date
    managerEmail: EmailStr
    approvedAccess: Optional[str] = None


# ============================================================
# REQUEST METRICS MIDDLEWARE
# ============================================================

# Middleware executes around incoming HTTP requests.
#
# This allows us to measure every request centrally rather
# than adding metric collection code to each API endpoint.
#
# The process:
# 1. Record the request start time.
# 2. Pass the request to the relevant endpoint.
# 3. Receive the endpoint's HTTP response.
# 4. Calculate the elapsed processing time.
# 5. Increment the request counter.
# 6. Record the duration in the histogram.
#
# This approach keeps monitoring separate from business logic.
@app.middleware("http")
async def collect_request_metrics(request: Request, call_next):

    # Start a high-resolution timer before processing begins.
    start_time = time.perf_counter()

    # Pass the request to the appropriate endpoint.
    # call_next returns the response generated by that endpoint.
    response = await call_next(request)

    # Calculate the total time taken to process the request.
    duration = time.perf_counter() - start_time

    # Use the registered route template rather than the literal URL.
    # This prevents each employee ID creating a separate metric series.
    route = request.scope.get("route")
    endpoint = getattr(route, "path", request.url.path)

    # Do not include Prometheus scrape requests in application
    # request metrics. Otherwise, monitoring itself would
    # continuously inflate the request count.
    if request.url.path != "/metrics":

        # Increment the total request counter.
        #
        # The labels identify the type of request and its
        # resulting HTTP status code.
        HTTP_REQUESTS.labels(
            method=request.method,
            endpoint=endpoint,
            status=str(response.status_code)
        ).inc()

        # Record the request duration in the histogram.
        HTTP_REQUEST_DURATION.labels(
            method=request.method,
            endpoint=endpoint
        ).observe(duration)

    # Return the original response unchanged.
    # Middleware should measure the request, not alter
    # the business response.
    return response


# ============================================================
# HEALTH CHECK ENDPOINT
# ============================================================

# GET /health
#
# Used by Docker or other monitoring systems to determine
# whether the API is responding.
#
# A successful response returns:
# {"status": "ok"}
#
# This is a basic availability check, not a comprehensive
# check of database or downstream service dependencies.
@app.get("/health")
def health():
    return {"status": "ok"}


# ============================================================
# PROMETHEUS METRICS ENDPOINT
# ============================================================

# GET /metrics
#
# Prometheus periodically calls this endpoint (scrapes it)
# to retrieve the metrics exposed by the application.
#
# generate_latest() converts the collected metrics into
# Prometheus exposition format.
#
# CONTENT_TYPE_LATEST sets the appropriate response content
# type so Prometheus can interpret the output correctly.
@app.get("/metrics")
def metrics():
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )


# ============================================================
# EMPLOYEE CREATION ENDPOINT
# ============================================================

# POST /employees
#
# Receives a validated employee record and simulates creating
# the employee in an HR system.
#
# The X-Correlation-ID header is supplied by n8n.
# It allows us to connect API log entries to the original
# n8n workflow execution.
@app.post("/employees")
def create_employee(
    employee: Employee,
    x_correlation_id: Optional[str] = Header(default=None)
):

    # Use the supplied correlation ID, or "missing" if the
    # calling system did not provide one.
    correlation_id = x_correlation_id or "missing"

    # --------------------------------------------------------
    # IDEMPOTENCY / DUPLICATE PROTECTION
    # --------------------------------------------------------

    # Check whether this employee ID already exists.
    #
    # This prevents the same employee from being created twice
    # if a request is accidentally submitted more than once.
    #
    # Return HTTP 409 Conflict when a duplicate is detected.
    if employee.employeeId in employees:

        # Log the duplicate event with its correlation ID.
        # This allows the event to be traced back to n8n.
        logger.warning(
            "ONBOARDING | correlation_id=%s | employee_id=%s | action=duplicate | status=409",
            correlation_id,
            employee.employeeId
        )

        raise HTTPException(
            status_code=409,
            detail="Employee already exists"
        )

    # --------------------------------------------------------
    # EMPLOYEE CREATION
    # --------------------------------------------------------

    # Convert the validated Pydantic model into a dictionary.
    # mode="json" ensures values such as dates are converted
    # into JSON-compatible representations.
    record = employee.model_dump(mode="json")

    # Store the employee using employeeId as the unique key.
    employees[employee.employeeId] = record

    # Record a successful creation event.
    # The correlation ID links this log to the originating
    # n8n workflow execution.
    logger.info(
        "ONBOARDING | correlation_id=%s | employee_id=%s | action=create | approved_access=%s | status=200",
        correlation_id,
        employee.employeeId,
        employee.approvedAccess or "not_supplied"
    )

    # Return a confirmation and the created employee record.
    return {
        "created": True,
        "employee": record
    }


# ============================================================
# EMPLOYEE RETRIEVAL ENDPOINT
# ============================================================

# GET /employees/{employee_id}
#
# Retrieves an employee using their unique employee ID.
#
# This simulates a basic HR system lookup endpoint.
@app.get("/employees/{employee_id}")
def get_employee(employee_id: str):

    # Return HTTP 404 if the requested employee does not exist.
    if employee_id not in employees:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    # Return the stored employee record.
    return employees[employee_id]
