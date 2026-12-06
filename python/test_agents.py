
import os

from dotenv import load_dotenv
from openai import OpenAI

from agents import (
    IdeaGeneratorAgent,
    ContentWriterAgent,
    HashtagSpecialistAgent
)

# Load configuration
load_dotenv()

model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

# Create the shared API client
client = OpenAI()

# Instantiate our first agent
idea_agent = IdeaGeneratorAgent(
    client=client,
    model=model
)

# Execute the agent
result = idea_agent.generate(
    brand_name="FinEdge Mumbai",
    audience="Financial executives and fintech leaders",
    topic="AI-powered fraud detection",
    tone="Professional and informative"
)

# Display the generated ideas
print("\nIDEA GENERATOR RESULTS")
print("=" * 50)

for index, idea in enumerate(result.ideas, start=1):
    print(f"\nIdea {index}: {idea}")

print("\nTotal ideas:", len(result.ideas))


# --------------------------------------------------
# Test Agent 2: Content Writer
# --------------------------------------------------

# For this test, select the first generated idea
selected_idea = result.ideas[0]

print("\n" + "=" * 50)
print("SELECTED IDEA")
print("=" * 50)
print(selected_idea)


# Instantiate the Content Writer Agent
writer_agent = ContentWriterAgent(
    client=client,
    model=model
)


# Pass the selected idea into Agent 2
draft_result = writer_agent.generate(
    brand_name="FinEdge Mumbai",
    audience="Financial executives and fintech leaders",
    selected_idea=selected_idea,
    tone="Professional and informative"
)


# Display the draft and confidence
print("\n" + "=" * 50)
print("CONTENT WRITER RESULTS")
print("=" * 50)

print("\nGenerated LinkedIn Post:\n")
print(draft_result.draft)

print("\nConfidence Score:", draft_result.confidence)

print("\nWord Count:", len(draft_result.draft.split()))


# --------------------------------------------------
# Test Agent 3: Hashtag Specialist
# --------------------------------------------------

hashtag_agent = HashtagSpecialistAgent(
    client=client,
    model=model
)

# Pass Agent 2's draft into Agent 3
hashtag_result = hashtag_agent.generate(
    brand_name="FinEdge Mumbai",
    audience="Financial executives and fintech leaders",
    draft=draft_result.draft
)

print("\n" + "=" * 50)
print("HASHTAG SPECIALIST RESULTS")
print("=" * 50)

for tag in hashtag_result.hashtags:
    print(tag)


# --------------------------------------------------
# Assemble the complete multi-agent response
# --------------------------------------------------

final_result = {
    "ideas": result.ideas,
    "draft": draft_result.draft,
    "confidence": draft_result.confidence,
    "hashtags": hashtag_result.hashtags
}

print("\n" + "=" * 50)
print("FINAL STRUCTURED OUTPUT")
print("=" * 50)

import json

print(json.dumps(final_result, indent=2))


