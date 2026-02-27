"""Thin wrappers around OpenAI vision models with structured output."""

import base64
from pathlib import Path

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI

from .schemas import ScreenAnalysis


def encode_image(image_path: str) -> str:
    """Read an image file and return its base64-encoded string."""
    return base64.b64encode(Path(image_path).read_bytes()).decode()


def build_messages(system_prompt: str, user_prompt: str, image_base64: str) -> list:
    """Build the multimodal message list for a vision model call."""
    return [
        SystemMessage(content=system_prompt),
        HumanMessage(
            content=[
                {"type": "text", "text": user_prompt},
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/jpeg;base64,{image_base64}"},
                },
            ]
        ),
    ]


def create_openai_structured(schema):
    """Create an OpenAI model with structured output for any Pydantic schema."""
    return ChatOpenAI(model="gpt-4o", temperature=0).with_structured_output(
        schema,
        method="function_calling",
    )