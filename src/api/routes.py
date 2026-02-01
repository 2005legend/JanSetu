"""
API routes for JanSetu application
"""

from fastapi import APIRouter, HTTPException, Request
from typing import Dict, Any
from datetime import datetime

from src.models import APIResponse, HealthCheck
from src.database import db_manager

router = APIRouter()


@router.get("/health", response_model=HealthCheck)
async def health_check():
    """Health check endpoint"""
    try:
        # Test database connection
        await db_manager.get_user_by_telegram_id("test")
        db_status = "connected"
    except Exception:
        db_status = "disconnected"
    
    return HealthCheck(
        status="healthy",
        database=db_status,
        telegram_bot="active",
        gemini_api="active",
        timestamp=datetime.now()
    )


@router.get("/stats")
async def get_stats():
    """Get application statistics"""
    # This would be implemented with actual database queries
    return APIResponse(
        success=True,
        message="Statistics retrieved successfully",
        data={
            "total_users": 0,
            "active_sessions": 0,
            "processed_requests": 0,
            "success_rate": 0.0
        }
    )


@router.post("/webhook/telegram")
async def telegram_webhook(request: Request):
    """Telegram webhook endpoint"""
    try:
        # Get the bot service from app state
        bot_service = request.app.state.bot_service
        
        # Get the update data
        update_data = await request.json()
        
        # Process the update
        await bot_service.process_update(update_data)
        
        return {"status": "ok"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/schemes")
async def get_schemes():
    """Get available government schemes"""
    # This would be implemented with actual database queries
    return APIResponse(
        success=True,
        message="Schemes retrieved successfully",
        data={
            "schemes": [
                {
                    "scheme_id": "pm_kisan",
                    "name": "PM-KISAN",
                    "description": "Income support for farmers",
                    "department": "Agriculture"
                },
                {
                    "scheme_id": "ayushman_bharat",
                    "name": "Ayushman Bharat",
                    "description": "Health insurance scheme",
                    "department": "Health"
                }
            ]
        }
    )


@router.get("/users/{telegram_id}/sessions")
async def get_user_sessions(telegram_id: str):
    """Get user sessions"""
    try:
        user = await db_manager.get_user_by_telegram_id(telegram_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # This would be implemented with actual session queries
        return APIResponse(
            success=True,
            message="User sessions retrieved successfully",
            data={
                "sessions": []
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))