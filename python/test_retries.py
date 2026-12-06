
from retry_utils import run_with_validation_retry
from validators import ContentValidationError


# --------------------------------------------------
# Test 1: Retry succeeds on second attempt
# --------------------------------------------------

attempts = 0


def generate_draft():
    global attempts

    attempts += 1

    if attempts == 1:
        return "Too short"

    return " ".join(["finance"] * 90)


def validate_result(draft):
    from validators import validate_draft
    validate_draft(draft)


result = run_with_validation_retry(
    operation=generate_draft,
    validator=validate_result,
    agent_name="Content Writer",
    execution_id="TEST-001",
    max_attempts=3
)

assert attempts == 2
assert len(result.split()) == 90

print("PASS: Retry succeeded on attempt 2")


# --------------------------------------------------
# Test 2: Validation fails on every attempt
# --------------------------------------------------

failure_attempts = 0


def always_invalid():
    global failure_attempts
    failure_attempts += 1
    return "Still too short"


try:
    run_with_validation_retry(
        operation=always_invalid,
        validator=validate_result,
        agent_name="Content Writer",
        execution_id="TEST-002",
        max_attempts=3
    )

except ContentValidationError:
    assert failure_attempts == 3
    print("PASS: Retry limit enforced")

else:
    raise AssertionError(
        "Expected ContentValidationError after 3 attempts"
    )


# --------------------------------------------------
# Test 3: Non-validation errors are not retried
# --------------------------------------------------

error_attempts = 0


def api_failure():
    global error_attempts
    error_attempts += 1
    raise ConnectionError("Simulated API connection failure")


try:
    run_with_validation_retry(
        operation=api_failure,
        validator=validate_result,
        agent_name="Content Writer",
        execution_id="TEST-003",
        max_attempts=3
    )

except ConnectionError:
    assert error_attempts == 1
    print("PASS: Non-validation error was not retried")

else:
    raise AssertionError(
        "Expected ConnectionError"
    )


print("\nAll retry tests passed.")
