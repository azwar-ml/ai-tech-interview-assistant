import os
from groq import Groq

PRIMARY_MODEL = "openai/gpt-oss-120b"
BACKUP_MODEL = "openai/gpt-oss-20b"


def generate_response(messages, raw_system_prompt):
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")

    system_msg = [{"role": "system", "content": raw_system_prompt}]
    full_payload = system_msg + messages
    yielded_text = False

    try:
        groq_client = Groq(api_key=GROQ_API_KEY)
        primary_stream = groq_client.chat.completions.create(
            model=PRIMARY_MODEL,
            messages=full_payload,
            max_completion_tokens=1500,
            reasoning_effort="low",
            stream=True
        )
        for chunk in primary_stream:
            if not getattr(chunk, "choices", None):
                continue
            content = getattr(chunk.choices[0].delta, "content", "") or ""
            if content:
                yielded_text = True
                yield chunk
    except Exception as primary_error:
        if yielded_text:
            raise Exception("The Groq primary model failed after the response started.")

        try:
            backup_yielded_text = False
            backup_stream = groq_client.chat.completions.create(
                model=BACKUP_MODEL,
                messages=full_payload,
                max_completion_tokens=1500,
                reasoning_effort="low",
                stream=True
            )
            for chunk in backup_stream:
                if not getattr(chunk, "choices", None):
                    continue
                content = getattr(chunk.choices[0].delta, "content", "") or ""
                if content:
                    backup_yielded_text = True
                    yield chunk
        except Exception as fallback_error:
            if backup_yielded_text:
                raise Exception("The Groq backup model failed after the response started.")
            raise Exception("Both Groq models are currently unavailable.")