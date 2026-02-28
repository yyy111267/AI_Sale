"""Agent触发API"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from schemas.agent import (
    AgentMiningRequest,
    AgentEnrichRequest,
    AgentScoreRequest,
    AgentSuggestRequest
)
from workflows.main_workflow import MainWorkflow
from workflows.data_workflow import DataWorkflow
from workflows.sdr_workflow import SDRWorkflow
from workflows.sales_workflow import SalesWorkflow
from workflows.state import CRMState

router = APIRouter()

# 初始化工作流
main_workflow = MainWorkflow()
data_workflow = DataWorkflow()
sdr_workflow = SDRWorkflow()
sales_workflow = SalesWorkflow()


@router.post("/data/mining")
async def trigger_data_mining(
    request: AgentMiningRequest,
    db: Session = Depends(get_db)
):
    """触发Data Agent挖掘"""
    try:
        leads = data_workflow.execute_mining(request.query, request.filters)
        
        return {
            "success": True,
            "leads": leads,
            "count": len(leads)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/data/enrich/{customer_id}")
async def trigger_data_enrich(
    customer_id: int,
    db: Session = Depends(get_db)
):
    """触发Data Agent补全"""
    try:
        enriched = data_workflow.execute_enrichment(customer_id, db)
        
        if "error" in enriched:
            raise HTTPException(status_code=404, detail=enriched["error"])
        
        return {
            "success": True,
            "enriched_data": enriched
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/sdr/score/{customer_id}")
async def trigger_sdr_score(
    customer_id: int,
    db: Session = Depends(get_db)
):
    """触发SDR Agent评分"""
    try:
        result = sdr_workflow.execute_scoring(customer_id, db)
        
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        
        return {
            "success": True,
            "ai_score": result["ai_score"],
            "recommendation": result["recommendation"],
            "summary": result.get("summary", ""),
            "rationale": result.get("rationale", "")
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/sales/suggest")
async def trigger_sales_suggest(
    request: AgentSuggestRequest,
    db: Session = Depends(get_db)
):
    """触发Sales Agent建议"""
    try:
        result = sales_workflow.execute_suggestion(
            request.customer_id,
            request.conversation_content,
            request.context,
            db
        )
        
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        
        return {
            "success": True,
            "suggested_response": result["suggested_response"],
            "sentiment": result["sentiment"],
            "win_rate": result["win_rate"],
            "risk_alerts": result.get("risk_alerts", []),
            "intent": result.get("intent", ""),
            "objection_type": result.get("objection_type")
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
