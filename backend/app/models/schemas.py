"""
Pydantic models for API requests and responses.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict


class Figure(BaseModel):
    """Figure model."""
    id: int
    slug: str
    name: str
    birth_date: Optional[str] = None
    death_date: Optional[str] = None
    era: str
    bio: Optional[str] = None


class Citation(BaseModel):
    """Citation model."""
    number: int
    source_title: str
    source_url: Optional[str] = None
    source_type: str
    figure_name: str
    location: Optional[str] = None


class ChatRequest(BaseModel):
    """Chat request model."""
    figure_slug: str = Field(..., description="Slug of the figure to chat with")
    message: str = Field(..., min_length=1, description="User's question or message")
    top_k: int = Field(5, ge=1, le=10, description="Number of passages to retrieve")
    min_similarity: float = Field(0.4, ge=0.0, le=1.0, description="Minimum similarity threshold")


class ChatResponse(BaseModel):
    """Chat response model."""
    success: bool
    figure: Optional[Dict] = None
    query: Optional[str] = None
    response: Optional[str] = None
    citations: Optional[List[Citation]] = None
    citations_used: Optional[List[int]] = None
    retrieved_passages: Optional[int] = None
    metadata: Optional[Dict] = None
    error: Optional[str] = None
