
from validators import (
    ContentValidationError,
    validate_ideas,
    validate_draft,
    validate_hashtags
)


# --------------------------------------------------
# Test 1: Valid ideas
# --------------------------------------------------

validate_ideas([
    "AI fraud detection",
    "Digital banking security",
    "Fintech customer trust"
])

print("PASS: Valid ideas accepted")


# --------------------------------------------------
# Test 2: Duplicate ideas rejected
# --------------------------------------------------

try:
    validate_ideas([
        "AI fraud detection",
        "AI fraud detection",
        "Customer trust"
    ])
except ContentValidationError:
    print("PASS: Duplicate ideas rejected")
else:
    raise AssertionError("Duplicate ideas were accepted")


# --------------------------------------------------
# Test 3: Short draft rejected
# --------------------------------------------------

try:
    validate_draft("This draft is too short.")
except ContentValidationError:
    print("PASS: Short draft rejected")
else:
    raise AssertionError("Short draft was accepted")


# --------------------------------------------------
# Test 4: Valid draft accepted
# --------------------------------------------------

valid_draft = " ".join(["finance"] * 90)

validate_draft(valid_draft)
print("PASS: Valid draft accepted")


# --------------------------------------------------
# Test 5: Valid hashtags
# --------------------------------------------------

validate_hashtags([
    "#Fintech",
    "#FraudDetection",
    "#FinancialSecurity"
])

print("PASS: Valid hashtags accepted")


# --------------------------------------------------
# Test 6: Duplicate hashtags rejected
# --------------------------------------------------

try:
    validate_hashtags([
        "#Fintech",
        "#fintech",
        "#AI"
    ])
except ContentValidationError:
    print("PASS: Duplicate hashtags rejected")
else:
    raise AssertionError("Duplicate hashtags were accepted")


print("\nAll validation tests passed.")
