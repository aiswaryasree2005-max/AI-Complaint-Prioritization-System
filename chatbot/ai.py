"""
ai.py
-----
LangChain + Google Gemini pipeline for the AI Complaint Prioritization System.

Responsibilities:
    1. Initialize the Gemini chat model via langchain-google-genai.
    2. Build a PromptTemplate instructing the model to analyze a complaint
       and return structured JSON.
    3. Run the chain and safely parse the JSON response.
    4. Handle parsing / API errors gracefully, returning a safe fallback
       dict rather than raising, so a view can always save *something*.
"""

import json
import logging
import re

from django.conf import settings
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

logger = logging.getLogger(__name__)

ALLOWED_PRIORITIES = {'High', 'Medium', 'Low'}

ALLOWED_CATEGORIES = {
    'Electrical', 'Water', 'Maintenance', 'Cleaning',
    'Internet', 'Security', 'Hostel', 'Academic', 'Other',
}

ALLOWED_DEPARTMENTS = {
    'Maintenance', 'Electrical', 'Network', 'Administration', 'Security',
}

REQUIRED_FIELDS = [
    'summary', 'category', 'priority', 'reason', 'department', 'response_message',
]

PROMPT_TEMPLATE = """You are an AI Complaint Prioritization Assistant.

Analyze the complaint below and return ONLY valid JSON. Do not include markdown
fences, explanations, or any text outside of the JSON object.

The JSON object must have exactly these fields:
- summary: a short one-sentence summary of the complaint
- category: one of {categories}
- priority: exactly one of High, Medium, Low
- reason: a brief explanation for why this priority was assigned
- department: one of {departments}
- response_message: a polite message that thanks the user, states the
  complaint has been registered, mentions the assigned priority, and
  informs the user it has been forwarded to the administrator

Complaint:
\"\"\"{complaint_text}\"\"\"

Return ONLY the JSON object.
"""


def _get_llm():
    """Initialize and return the Gemini chat model."""
    if not settings.GEMINI_API_KEY:
        raise RuntimeError(
            'GEMINI_API_KEY is not set. Add it to your .env file before '
            'submitting complaints.'
        )
    return ChatGoogleGenerativeAI(
        model=settings.GEMINI_MODEL_NAME,
        google_api_key=settings.GEMINI_API_KEY,
        temperature=0.2,
    )


def _build_chain():
    """Build the LangChain prompt | llm pipeline."""
    prompt = PromptTemplate(
        input_variables=['complaint_text'],
        partial_variables={
            'categories': ', '.join(sorted(ALLOWED_CATEGORIES)),
            'departments': ', '.join(sorted(ALLOWED_DEPARTMENTS)),
        },
        template=PROMPT_TEMPLATE,
    )
    llm = _get_llm()
    return prompt | llm


def _extract_json(raw_text: str) -> dict:
    """
    Extract a JSON object from the model's raw text response.

    Gemini sometimes wraps JSON in ```json ... ``` fences or adds stray
    text around it, so we defensively locate the outermost {...} block.
    """
    text = raw_text.strip()

    # Strip markdown code fences if present.
    fence_match = re.search(r'```(?:json)?\s*(.*?)```', text, re.DOTALL)
    if fence_match:
        text = fence_match.group(1).strip()

    # Fall back to locating the first {...} block.
    if not text.startswith('{'):
        brace_match = re.search(r'\{.*\}', text, re.DOTALL)
        if brace_match:
            text = brace_match.group(0)

    return json.loads(text)


def _validate_and_normalize(data: dict) -> dict:
    """Ensure all required fields exist and values fall within allowed sets."""
    normalized = {}

    for field in REQUIRED_FIELDS:
        normalized[field] = str(data.get(field, '')).strip()

    if normalized['priority'] not in ALLOWED_PRIORITIES:
        normalized['priority'] = 'Medium'  # safe default

    if normalized['category'] not in ALLOWED_CATEGORIES:
        normalized['category'] = 'Other'

    if normalized['department'] not in ALLOWED_DEPARTMENTS:
        normalized['department'] = 'Administration'

    if not normalized['response_message']:
        normalized['response_message'] = (
            f"Thank you for reporting this issue. Your complaint has been "
            f"registered successfully and marked as {normalized['priority'].upper()} "
            f"priority. It has been forwarded to the administrator."
        )

    return normalized


def _fallback_result(complaint_text: str, error: str) -> dict:
    """Fallback structure used when the AI call or parsing fails."""
    return {
        'summary': complaint_text[:120],
        'category': 'Other',
        'priority': 'Medium',
        'reason': f'Automatic classification unavailable ({error}). Defaulted to Medium priority for review.',
        'department': 'Administration',
        'response_message': (
            'Thank you for reporting this issue. Your complaint has been registered '
            'successfully and will be reviewed by the administrator shortly.'
        ),
    }


def analyze_complaint(complaint_text: str) -> dict:
    """
    Run the complaint through the LangChain + Gemini pipeline.

    Always returns a dict containing: summary, category, priority, reason,
    department, response_message. Never raises — on any failure it returns
    a safe fallback dict so the complaint can still be saved.
    """
    try:
        chain = _build_chain()
        response = chain.invoke({'complaint_text': complaint_text})
        raw_text = getattr(response, 'content', str(response))
        data = _extract_json(raw_text)
        return _validate_and_normalize(data)
    except json.JSONDecodeError as exc:
        logger.error('Failed to parse Gemini JSON response: %s', exc)
        return _fallback_result(complaint_text, 'invalid AI response format')
    except Exception as exc:  # noqa: BLE001 - we want to catch everything and degrade gracefully
        logger.error('Gemini analysis failed: %s', exc)
        return _fallback_result(complaint_text, 'AI service error')
