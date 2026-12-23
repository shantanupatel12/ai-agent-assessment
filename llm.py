"""One place that talks to the AI model. The key comes only from the environment."""
import os

from guards import with_retry

MODEL = os.environ.get("MODEL", "gemini-3.8-flash")
BASE_URL = os.environ.get(
    "BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/"
)


@with_retry(retries=3, base=10)
def chat(messages: list[dict], json_mode: bool = False) -> str:
    from openai import OpenAI

    client = OpenAI(
        api_key=os.environ["GEMINI_API_KEY"],
        base_url=BASE_URL,
        timeout=60,
        max_retries=0,
    )
    extra = {"response_format": {"type": "json_object"}} if json_mode else {}
    resp = client.chat.completions.create(
        model=MODEL, temperature=0, messages=messages, **extra
    )
    return resp.choices[0].message.content or ""
