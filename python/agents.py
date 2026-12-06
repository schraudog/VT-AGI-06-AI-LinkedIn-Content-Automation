
from openai import OpenAI
from pydantic import BaseModel, Field


# --------------------------------------------------
# Structured output for our Idea Generator
# --------------------------------------------------

class IdeaOutput(BaseModel):
    ideas: list[str] = Field(
        description="Exactly three LinkedIn post ideas"
    )



# --------------------------------------------------
# Structured output for Content Writer
# --------------------------------------------------

class DraftOutput(BaseModel):
    draft: str = Field(
        description="Complete LinkedIn post, 75-125 words"
    )

    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description="Self-assessed draft quality score"
    )


# --------------------------------------------------
# Structured output for Hashtag Specialist
# --------------------------------------------------

class HashtagOutput(BaseModel):
    hashtags: list[str] = Field(
        description="Three to five relevant LinkedIn hashtags"
    )


# --------------------------------------------------
# Agent 1: Idea Generator
# --------------------------------------------------

class IdeaGeneratorAgent:

    def __init__(self, client: OpenAI, model: str):
        self.client = client
        self.model = model

        self.instructions = """
        You are the Idea Generator Agent for a fintech
        company's LinkedIn content automation system.

        Your responsibility is to propose compelling,
        professional LinkedIn content ideas.

        Rules:
        1. Generate exactly three distinct ideas.
        2. Align ideas with the company's brand.
        3. Consider the target audience.
        4. Follow the requested tone.
        5. Avoid misleading financial claims.
        6. Do not write the complete LinkedIn post.
        """

    def generate(
        self,
        brand_name: str,
        audience: str,
        topic: str,
        tone: str
    ) -> IdeaOutput:

        prompt = f"""
        Brand: {brand_name}
        Audience: {audience}
        Topic: {topic}
        Tone: {tone}

        Generate exactly three LinkedIn post ideas.
        """

        response = self.client.responses.parse(
            model=self.model,
            instructions=self.instructions,
            input=prompt,
            text_format=IdeaOutput
        )

        if response.output_parsed is None:
            raise ValueError(
                "Idea Generator returned no parsed output."
            )

        result = response.output_parsed

        if len(result.ideas) != 3:
            raise ValueError(
                "Idea Generator must return exactly three ideas."
            )

        return result


# --------------------------------------------------
# Agent 2: Content Writer
# --------------------------------------------------

class ContentWriterAgent:

    def __init__(self, client: OpenAI, model: str):
        self.client = client
        self.model = model

        self.instructions = """
        You are the Content Writer Agent for FinEdge
        Mumbai's LinkedIn content automation system.

        Your responsibility is to transform a selected
        content idea into a professional LinkedIn post.

        Rules:
        1. Write a complete LinkedIn post of 75-125 words.
        2. Follow the selected idea closely.
        3. Match the brand, target audience and tone.
        4. Use clear, engaging professional language.
        5. Avoid unsupported statistics and claims.
        6. Do not invent facts about the company.
        7. Do not include hashtags. Another agent
           will handle hashtag generation.
        8. Assign a confidence score from 0.0 to 1.0
           based on how well the draft meets the
           requested requirements.

        Return the draft and confidence score.
        """

    def generate(
        self,
        brand_name: str,
        audience: str,
        selected_idea: str,
        tone: str
    ) -> DraftOutput:

        prompt = f"""
        Brand: {brand_name}
        Target audience: {audience}
        Selected content idea: {selected_idea}
        Tone: {tone}

        Write the LinkedIn post based on the selected idea.
        """

        response = self.client.responses.parse(
            model=self.model,
            instructions=self.instructions,
            input=prompt,
            text_format=DraftOutput
        )

        if response.output_parsed is None:
            raise ValueError(
                "Content Writer returned no parsed output."
            )

        return response.output_parsed


# --------------------------------------------------
# Agent 3: Hashtag Specialist
# --------------------------------------------------

class HashtagSpecialistAgent:

    def __init__(self, client: OpenAI, model: str):
        self.client = client
        self.model = model

        self.instructions = """
        You are the Hashtag Specialist Agent for a
        fintech company's LinkedIn content system.

        Your responsibility is to analyze a completed
        LinkedIn draft and select relevant hashtags.

        Rules:
        1. Generate between three and five hashtags.
        2. Every hashtag must begin with #.
        3. Hashtags must be relevant to the draft.
        4. Prefer professional, industry-specific terms.
        5. Avoid generic engagement-bait hashtags.
        6. Do not repeat hashtags.
        7. Do not rewrite or modify the LinkedIn draft.
        8. Do not invent company-specific hashtags.

        Return only the structured hashtag output.
        """

    def generate(
        self,
        brand_name: str,
        audience: str,
        draft: str
    ) -> HashtagOutput:

        prompt = f"""
        Brand: {brand_name}
        Target audience: {audience}

        Completed LinkedIn draft:
        {draft}

        Generate three to five relevant hashtags.
        """

        response = self.client.responses.parse(
            model=self.model,
            instructions=self.instructions,
            input=prompt,
            text_format=HashtagOutput
        )

        if response.output_parsed is None:
            raise ValueError(
                "Hashtag Specialist returned no parsed output."
            )

        result = response.output_parsed

        # Validate the required hashtag count
        if not 3 <= len(result.hashtags) <= 5:
            raise ValueError(
                "Hashtag Specialist must return 3-5 hashtags."
            )

        # Validate the hashtag format and uniqueness
        if any(
            not tag.startswith("#") or len(tag) < 2
            for tag in result.hashtags
        ):
            raise ValueError(
                "Every hashtag must begin with # and contain text."
            )

        normalized_tags = [
            tag.casefold() for tag in result.hashtags
        ]

        if len(normalized_tags) != len(set(normalized_tags)):
            raise ValueError(
                "Hashtag Specialist returned duplicate hashtags."
            )

        return result
