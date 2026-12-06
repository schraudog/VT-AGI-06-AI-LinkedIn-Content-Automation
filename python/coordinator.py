
import logging
import time

from openai import OpenAI
from pydantic import BaseModel, Field

from agents import (
    IdeaGeneratorAgent,
    ContentWriterAgent,
    HashtagSpecialistAgent
)

from validators import (
    validate_ideas,
    validate_draft,
    validate_hashtags
)

from retry_utils import run_with_validation_retry

logger = logging.getLogger(__name__)


# --------------------------------------------------
# Final output contract
# --------------------------------------------------

class LinkedInResult(BaseModel):
    ideas: list[str]
    draft: str
    confidence: float = Field(ge=0.0, le=1.0)
    hashtags: list[str]


# --------------------------------------------------
# Multi-Agent Coordinator
# --------------------------------------------------

class LinkedInCoordinator:

    def __init__(self, client: OpenAI, model: str):

        self.idea_agent = IdeaGeneratorAgent(client, model)
        self.writer_agent = ContentWriterAgent(client, model)
        self.hashtag_agent = HashtagSpecialistAgent(client, model)

    def generate(
        self,
        brand_name: str,
        audience: str,
        topic: str,
        tone: str,
        execution_id: str
    ) -> LinkedInResult:

        start_time = time.perf_counter()
        stage = "Initialization"

        logger.info(
            "[%s] Workflow started",
            execution_id
        )

        try:
            # --------------------------------------
            # Agent 1: Idea Generator
            # --------------------------------------

            stage = "Idea Generator"

            logger.info(
                "[%s] Starting %s",
                execution_id, stage
            )

            ideas_result = run_with_validation_retry(
                operation=lambda: self.idea_agent.generate(
                    brand_name=brand_name,
                    audience=audience,
                    topic=topic,
                    tone=tone
                ),
                validator=lambda result: validate_ideas(result.ideas),
                agent_name="Idea Generator",
                execution_id=execution_id,
                max_attempts=3
            )


            selected_idea = ideas_result.ideas[0]

            logger.info(
                "[%s] %s completed and validated",
                execution_id, stage
            )

            # --------------------------------------
            # Agent 2: Content Writer
            # --------------------------------------

            stage = "Content Writer"

            logger.info(
                "[%s] Starting %s",
                execution_id, stage
            )

            draft_result = run_with_validation_retry(
                operation=lambda: self.writer_agent.generate(
                    brand_name=brand_name,
                    audience=audience,
                    selected_idea=selected_idea,
                    tone=tone
                ),
                validator=lambda result: validate_draft(result.draft),
                agent_name="Content Writer",
                execution_id=execution_id,
                max_attempts=3
            )


            logger.info(
                "[%s] %s completed: %d words",
                execution_id,
                stage,
                len(draft_result.draft.split())
            )

            # --------------------------------------
            # Agent 3: Hashtag Specialist
            # --------------------------------------

            stage = "Hashtag Specialist"

            logger.info(
                "[%s] Starting %s",
                execution_id, stage
            )

            hashtag_result = run_with_validation_retry(
                operation=lambda: self.hashtag_agent.generate(
                    brand_name=brand_name,
                    audience=audience,
                    draft=draft_result.draft
                ),
                validator=lambda result: validate_hashtags(result.hashtags),
                agent_name="Hashtag Specialist",
                execution_id=execution_id,
                max_attempts=3
            )


            logger.info(
                "[%s] %s completed: %d hashtags",
                execution_id,
                stage,
                len(hashtag_result.hashtags)
            )

            # --------------------------------------
            # Assemble the final response
            # --------------------------------------

            stage = "Response Assembly"

            result = LinkedInResult(
                ideas=ideas_result.ideas,
                draft=draft_result.draft,
                confidence=draft_result.confidence,
                hashtags=hashtag_result.hashtags
            )

            duration = time.perf_counter() - start_time

            logger.info(
                "[%s] Workflow SUCCESS in %.2f seconds",
                execution_id, duration
            )

            return result

        except Exception:
            duration = time.perf_counter() - start_time

            logger.exception(
                "[%s] Workflow FAILED at %s after %.2f seconds",
                execution_id,
                stage,
                duration
            )

            raise
