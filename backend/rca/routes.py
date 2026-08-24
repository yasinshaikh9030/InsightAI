import logging
from fastapi import APIRouter, HTTPException
from backend.rca.adapter import DatasetNotFoundError, load_dataset
from backend.rca.agent import analyze
from backend.rca.schemas import RCARequest, RCAResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/rca", tags=["Root Cause Analysis"])


@router.post("/analyze", response_model=RCAResponse)
async def analyze_root_cause(request: RCARequest):
    logger.info("RCA request received for dataset '%s'", request.dataset_id)
    try:
        dataframe = load_dataset(request.dataset_id)
        result = analyze(dataframe, request.question)
        logger.info("RCA response generated for dataset '%s'", request.dataset_id)
        return RCAResponse(question=request.question, dataset_id=request.dataset_id, **result)
    except DatasetNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except Exception:
        logger.exception("RCA analysis failed")
        raise HTTPException(status_code=500, detail="RCA analysis failed. Please verify the dataset and try again.")
