
import logging
import os
import uuid

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Response
from openai import OpenAI, OpenAIError
from pydantic import BaseModel, ValidationError

from coordinator import LinkedInCoordinator, LinkedInResult
from logging_config import configure_logging
from validators import ContentValidationError


# --------------------------------------------------
# 1. Configuration and logging
# --------------------------------------------------

load_dotenv()
configure_logging()

logger = logging.getLogger(__name__)

MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")


# --------------------------------------------------
# 2. OpenAI client and coordinator
# --------------------------------------------------

client = OpenAI()

coordinator = LinkedInCoordinator(
    client=client,
    model=MODEL
)


# --------------------------------------------------
# 3. FastAPI application
# --------------------------------------------------

app = FastAPI(
    title="FinEdge LinkedIn Content Automation",
    description="AI-powered multi-agent LinkedIn microservice",
    version="1.2.0"
)


# --------------------------------------------------
# 4. Request model
# --------------------------------------------------

class LinkedInRequest(BaseModel):
    brand_name: str
    audience: str
    topic: str
    tone: str = "professional"


# --------------------------------------------------
# 5. Health endpoint
# --------------------------------------------------

@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "FinEdge LinkedIn Automation"
    }


# --------------------------------------------------
# 6. Multi-agent LinkedIn endpoint
# --------------------------------------------------

@app.post("/linkedin", response_model=LinkedInResult)
def generate_linkedin_post(
    request: LinkedInRequest,
    response: Response
):

    # Unique identifier for this execution
    execution_id = str(uuid.uuid4())

    # Return this ID as an HTTP response header
    response.headers["X-Execution-ID"] = execution_id

    logger.info(
        "[%s] Received LinkedIn request",
        execution_id
    )

    try:
        result = coordinator.generate(
            brand_name=request.brand_name,
            audience=request.audience,
            topic=request.topic,
            tone=request.tone,
            execution_id=execution_id
        )

        return result

    except (
        OpenAIError,
        ContentValidationError,
        ValidationError,
        ValueError
    ) as error:

        logger.warning(
            "[%s] Request failed: %s",
            execution_id,
            type(error).__name__
        )

        raise HTTPException(
            status_code=502,
            detail={
                "message": "AI content generation failed.",
                "execution_id": execution_id
            },
            headers={"X-Execution-ID": execution_id}
        ) from error

    except Exception as error:

        logger.error(
            "[%s] Unexpected server error: %s",
            execution_id,
            type(error).__name__
        )

        raise HTTPException(
            status_code=500,
            detail={
                "message": "Internal server error.",
                "execution_id": execution_id
            },
            headers={"X-Execution-ID": execution_id}
        ) from error
