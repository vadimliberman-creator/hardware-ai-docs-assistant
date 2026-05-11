"""Pydantic schemas for the /api/analyze endpoint."""
from pydantic import BaseModel, Field


class AnalysisRequest(BaseModel):
    component_name: str = Field(..., description="Part number, e.g. 'XC7A35T' or 'NE555'.")
    query: str = Field(..., description="Engineer's natural-language question about the component.")


class AnalysisResponse(BaseModel):
    status: str
    component: str
    insights: dict
