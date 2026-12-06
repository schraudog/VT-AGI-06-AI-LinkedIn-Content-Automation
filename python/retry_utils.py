
import logging
from typing import Callable, TypeVar

from validators import ContentValidationError


logger = logging.getLogger(__name__)

T = TypeVar("T")


def run_with_validation_retry(
    operation: Callable[[], T],
    validator: Callable[[T], None],
    agent_name: str,
    execution_id: str,
    max_attempts: int = 3
) -> T:
    """
    Run an agent operation and validate its output.

    Retry only when the output fails content validation.
    Stop immediately for API errors or unexpected failures.

    max_attempts includes the initial attempt.
    """

    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")

    for attempt in range(1, max_attempts + 1):

        logger.info(
            "[%s] %s attempt %d/%d",
            execution_id,
            agent_name,
            attempt,
            max_attempts
        )

        # API errors propagate without retrying
        result = operation()

        try:
            validator(result)

            logger.info(
                "[%s] %s validation passed on attempt %d",
                execution_id,
                agent_name,
                attempt
            )

            return result

        except ContentValidationError as error:

            logger.warning(
                "[%s] %s validation failed on attempt %d/%d: %s",
                execution_id,
                agent_name,
                attempt,
                max_attempts,
                error
            )

            if attempt == max_attempts:
                logger.error(
                    "[%s] %s exhausted all %d attempts",
                    execution_id,
                    agent_name,
                    max_attempts
                )
                raise

    raise RuntimeError("Retry loop exited unexpectedly")
