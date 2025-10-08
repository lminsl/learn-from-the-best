"""
Chat API endpoints.
"""

from fastapi import APIRouter
from ..models.schemas import ChatRequest, ChatResponse, Citation
from ..services.rag import chat as rag_chat

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """
    Chat with a figure using RAG pipeline.

    Args:
        request: ChatRequest with figure_slug and message

    Returns:
        ChatResponse with the figure's response and citations
    """
    result = rag_chat(
        figure_slug=request.figure_slug,
        query=request.message,
        top_k=request.top_k,
        min_similarity=request.min_similarity
    )

    # Convert citations to Pydantic models
    if result.get('success') and result.get('citations'):
        result['citations'] = [Citation(**citation) for citation in result['citations']]

    return ChatResponse(**result)
