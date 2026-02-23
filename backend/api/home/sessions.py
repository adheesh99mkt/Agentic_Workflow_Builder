"""
Agent Sessions API Router
Handles conversational agent refinement through sessions
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm.attributes import flag_modified
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
import logging

from backend.middleware.auth import get_current_user, TokenData
from backend.database import get_db
from backend.models import Agent, AgentSession, User, SessionStatus, SessionType
from backend.services.developer.openai_client import get_openai_client

logger = logging.getLogger(__name__)

sessions_router = APIRouter(prefix="/sessions", tags=["sessions"])


# Pydantic schemas
class SessionMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime


class SendMessageRequest(BaseModel):
    message: str


class SendMessageResponse(BaseModel):
    session_id: str
    message: SessionMessage
    agent_updated: bool
    preview_available: bool


class SessionResponse(BaseModel):
    session_id: str
    agent_id: str
    agent_name: str
    status: str
    session_type: str
    messages: List[SessionMessage]
    context: Dict[str, Any]
    created_at: datetime
    updated_at: datetime


class ConfirmAgentRequest(BaseModel):
    activate: bool = True


class ConfirmAgentResponse(BaseModel):
    agent_id: str
    agent_name: str
    is_active: bool
    message: str


@sessions_router.get("/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: str,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get agent session details including conversation history
    """
    # Get session
    result = await db.execute(
        select(AgentSession).where(AgentSession.id == session_id)
    )
    session = result.scalar_one_or_none()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session '{session_id}' not found"
        )
    
    # Verify user has access
    user_result = await db.execute(
        select(User).where(User.keycloak_id == current_user.user_id)
    )
    user = user_result.scalar_one_or_none()
    
    if not user or session.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    # Get agent
    agent_result = await db.execute(
        select(Agent).where(Agent.id == session.agent_id)
    )
    agent = agent_result.scalar_one_or_none()
    
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    
    # Format messages (stored in context["messages"])
    raw_messages = (session.context or {}).get("messages", [])
    messages = [
        SessionMessage(
            role=msg.get("role", "user"),
            content=msg.get("content", ""),
            timestamp=datetime.fromisoformat(msg.get("timestamp", datetime.utcnow().isoformat()))
        )
        for msg in raw_messages
    ]
    
    return SessionResponse(
        session_id=str(session.id),
        agent_id=str(agent.id),
        agent_name=agent.name,
        status=session.status.value,
        session_type=session.session_type.value,
        messages=messages,
        context=session.context or {},
        created_at=session.created_at,
        updated_at=session.updated_at
    )


@sessions_router.post("/{session_id}/message", response_model=SendMessageResponse)
async def send_message(
    session_id: str,
    request: SendMessageRequest,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Send a message to refine the agent through conversation
    
    Examples:
    - "Change the date range to last 90 days"
    - "Group by product category instead of product name"
    - "Add a filter for status = 'completed'"
    """
    # Get session
    result = await db.execute(
        select(AgentSession).where(AgentSession.id == session_id)
    )
    session = result.scalar_one_or_none()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session '{session_id}' not found"
        )
    
    # Verify user has access
    user_result = await db.execute(
        select(User).where(User.keycloak_id == current_user.user_id)
    )
    user = user_result.scalar_one_or_none()
    
    if not user or session.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    # Check session is active
    if session.status != SessionStatus.active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Session is {session.status.value}, cannot send messages"
        )
    
    # Get agent
    agent_result = await db.execute(
        select(Agent).where(Agent.id == session.agent_id)
    )
    agent = agent_result.scalar_one_or_none()
    
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    
    # Add user message to session (stored in context["messages"])
    user_message = {
        "role": "user",
        "content": request.message,
        "timestamp": datetime.utcnow().isoformat()
    }

    ctx = dict(session.context or {})
    ctx.setdefault("messages", [])
    ctx["messages"].append(user_message)
    session.context = ctx
    flag_modified(session, "context")
    
    # Process message with AI to update agent workflow
    openai_client = get_openai_client()
    
    # Build conversation context
    system_prompt = f"""You are an AI assistant helping users customize their data analysis agents.

Current Agent:
- Name: {agent.name}
- Type: {agent.engine_type}
- Description: {agent.description}

Template Context:
{session.context.get('workflow_template', {})}

User's Request: {request.message}

Your task:
1. Understand what the user wants to change
2. Update the workflow definition accordingly
3. Explain what you changed in a friendly way
4. If the request is unclear, ask for clarification

Respond in JSON format:
{{
    "response": "Your friendly explanation",
    "workflow_updated": true/false,
    "updated_workflow": {{...}} or null,
    "needs_clarification": true/false
}}
"""
    
    try:
        response = await openai_client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": request.message}
            ],
            response_format={"type": "json_object"},
            temperature=0.7
        )
        
        ai_response = response.choices[0].message.content
        import json
        parsed_response = json.loads(ai_response)
        
        # Update agent workflow if changed
        agent_updated = False
        if parsed_response.get("workflow_updated") and parsed_response.get("updated_workflow"):
            agent.workflow_definition = parsed_response["updated_workflow"]
            agent_updated = True
        
        # Add assistant message to session
        assistant_message = {
            "role": "assistant",
            "content": parsed_response.get("response", "I've updated the agent based on your request."),
            "timestamp": datetime.utcnow().isoformat(),
            "workflow_updated": agent_updated
        }
        
        ctx["messages"].append(assistant_message)
        session.context = ctx
        flag_modified(session, "context")
        session.updated_at = datetime.utcnow()
        
        await db.commit()
        await db.refresh(session)
        
        logger.info(f"Processed message for session {session_id}, agent_updated={agent_updated}")
        
        return SendMessageResponse(
            session_id=str(session.id),
            message=SessionMessage(
                role="assistant",
                content=assistant_message["content"],
                timestamp=datetime.fromisoformat(assistant_message["timestamp"])
            ),
            agent_updated=agent_updated,
            preview_available=agent_updated
        )
        
    except Exception as e:
        logger.error(f"Error processing message: {e}")
        
        # Add error message
        error_message = {
            "role": "assistant",
            "content": "I'm sorry, I encountered an error processing your request. Could you rephrase that?",
            "timestamp": datetime.utcnow().isoformat(),
            "error": str(e)
        }
        
        ctx["messages"].append(error_message)
        session.context = ctx
        flag_modified(session, "context")
        await db.commit()
        
        return SendMessageResponse(
            session_id=str(session.id),
            message=SessionMessage(
                role="assistant",
                content=error_message["content"],
                timestamp=datetime.fromisoformat(error_message["timestamp"])
            ),
            agent_updated=False,
            preview_available=False
        )


@sessions_router.post("/{session_id}/confirm", response_model=ConfirmAgentResponse)
async def confirm_agent(
    session_id: str,
    request: ConfirmAgentRequest,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Confirm the agent and optionally activate it
    
    This completes the session and makes the agent ready for use
    """
    # Get session
    result = await db.execute(
        select(AgentSession).where(AgentSession.id == session_id)
    )
    session = result.scalar_one_or_none()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session '{session_id}' not found"
        )
    
    # Verify user has access
    user_result = await db.execute(
        select(User).where(User.keycloak_id == current_user.user_id)
    )
    user = user_result.scalar_one_or_none()
    
    if not user or session.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    # Get agent
    agent_result = await db.execute(
        select(Agent).where(Agent.id == session.agent_id)
    )
    agent = agent_result.scalar_one_or_none()
    
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    
    # Update session status
    session.status = SessionStatus.COMPLETED
    session.completed_at = datetime.utcnow()
    
    # Activate agent if requested
    if request.activate:
        agent.status = "active"
    
    await db.commit()
    await db.refresh(agent)
    
    logger.info(f"Confirmed agent {agent.id} from session {session_id}, status={agent.status}")
    
    message = f"Agent '{agent.name}' has been "
    if request.activate:
        message += "activated and is ready to use!"
    else:
        message += "saved as a draft. You can activate it later."
    
    return ConfirmAgentResponse(
        agent_id=str(agent.id),
        agent_name=agent.name,
        is_active=(agent.status == "active"),
        message=message
    )


@sessions_router.delete("/{session_id}")
async def delete_session(
    session_id: str,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete an agent session (and optionally the draft agent)
    """
    # Get session
    result = await db.execute(
        select(AgentSession).where(AgentSession.id == session_id)
    )
    session = result.scalar_one_or_none()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session '{session_id}' not found"
        )
    
    # Verify user has access
    user_result = await db.execute(
        select(User).where(User.keycloak_id == current_user.user_id)
    )
    user = user_result.scalar_one_or_none()
    
    if not user or session.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    # Mark session as abandoned
    session.status = SessionStatus.ABANDONED
    session.completed_at = datetime.utcnow()
    
    await db.commit()
    
    logger.info(f"Deleted session {session_id}")
    
    return {"message": "Session deleted successfully"}


@sessions_router.get("/agent/{agent_id}/sessions")
async def list_agent_sessions(
    agent_id: str,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List all sessions for a specific agent
    """
    # Get user
    user_result = await db.execute(
        select(User).where(User.keycloak_id == current_user.user_id)
    )
    user = user_result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get sessions
    result = await db.execute(
        select(AgentSession).where(
            AgentSession.agent_id == agent_id,
            AgentSession.user_id == user.id
        ).order_by(AgentSession.created_at.desc())
    )
    sessions = result.scalars().all()
    
    return {
        "sessions": [
            {
                "session_id": str(s.id),
                "status": s.status.value,
                "session_type": s.session_type.value,
                "message_count": len((s.context or {}).get("messages", [])),
                "created_at": s.created_at.isoformat(),
                "updated_at": s.updated_at.isoformat(),
                "completed_at": s.completed_at.isoformat() if s.completed_at else None
            }
            for s in sessions
        ],
        "total": len(sessions)
    }
