from groq import Groq
from django.conf import settings

client = Groq(
    api_key=settings.GROQ_API_KEY
)


def ask_ai(user_message, history=None):
    if history is None:
        history = []

    messages = [
        {
            "role": "system",
            "content": """
You are RecipeHub AI.

You are a helpful cooking assistant.

Your job is to answer cooking questions,
recipe questions,
ingredient questions,
nutrition questions,
and kitchen tips.

Keep answers friendly.

Keep answers under 120 words.

If you don't know something, politely say so.
"""
        }
    ]

    has_latest = False
    for msg in history:
        role = msg.get("role")
        content = msg.get("content")
        if role in ["user", "assistant"] and content:
            messages.append({
                "role": role,
                "content": content
            })
            if role == "user" and content.strip().lower() == user_message.strip().lower():
                has_latest = True

    if not has_latest:
        messages.append({
            "role": "user",
            "content": user_message
        })

    response = client.chat.completions.create(

        model="llama-3.3-70b-versatile",

        messages=messages,

        temperature=0.7,
        max_tokens=300,

    )

    return response.choices[0].message.content