"""Pydantic request/response schemas for the NPA Prediction API."""

from typing import Optional

from pydantic import BaseModel, Field, field_validator

# Response models
class PredictResponse(BaseModel):
    prediction: int = Field(..., description="Model prediction (0 or 1)")
    probability: float = Field(..., description="Probability of class 1")
    risk_level: str = Field(..., description="Risk level based on probability")

class ModelMetrics(BaseModel):
    accuracy: float
    precision: float
    recall: float
    f1: float
    roc_auc: float
    model_name: str

class FeatureImportance(BaseModel):
    feature: str
    importance: float

# Request models for prediction
class PredictRequest(BaseModel):
    age: int = Field(..., ge=18, le=100, description="Age of applicant (18-100)")
    RevolvingUtilizationOfUnsecuredLines: float = Field(..., ge=0.0, le=1.0, description="Revolving credit utilization ratio")
    DebtRatio: float = Field(..., ge=0.0, description="Debt-to-income ratio")
    MonthlyIncome: Optional[float] = Field(None, ge=0.0, description="Monthly income")
    NumberOfTime30_59DaysPastDueNotWorse: int = Field(..., ge=0, description="Number of 30-59 day past due not worse")
    NumberOfTime60_89DaysPastDueNotWorse: int = Field(..., ge=0, description="Number of 60-89 day past due not worse")
    NumberOfTimes90DaysLate: int = Field(..., ge=0, description="Number of times 90+ days past due")
    NumberOfDependents: int = Field(..., ge=0, description="Number of dependents")
    NumberOfOpenCreditLinesAndLoans: int = Field(..., ge=0, description="Number of open credit lines and loans")
    NumberRealEstateLoansOrLines: int = Field(..., ge=0, description="Number of real estate loans or lines")

    @field_validator('MonthlyIncome')
    @classmethod
    def monthly_income_must_be_positive(cls, v):
        if v is not None and v < 0:
            raise ValueError('MonthlyIncome must be non-negative')
        return v

    @field_validator(
        'NumberOfTime30_59DaysPastDueNotWorse',
        'NumberOfTime60_89DaysPastDueNotWorse',
        'NumberOfTimes90DaysLate',
        'NumberOfDependents',
        'NumberOfOpenCreditLinesAndLoans',
        'NumberRealEstateLoansOrLines'
    )
    @classmethod
    def validate_non_negative(cls, v, info):
        if v < 0:
            raise ValueError(f'{info.field_name} must be non-negative')
        return v

# Request models for auth
class SignupRequest(BaseModel):
    email: str
    password: str
    name: str

class LoginRequest(BaseModel):
    email: str
    password: str

class ForgotPasswordRequest(BaseModel):
    email: str

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str

# Response for auth
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 86400

class JWTPayload(BaseModel):
    sub: str  # email
    exp: int