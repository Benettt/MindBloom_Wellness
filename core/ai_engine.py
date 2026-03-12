from groq import Groq

def _client(api_key: str) -> Groq:
    return Groq(api_key=api_key)


def analyze_journal(api_key: str, journal_text: str) -> dict:
    """Return AI insight + sentiment label for a journal entry."""
    client = _client(api_key)
    prompt = f"""You are a compassionate mental wellness coach.
Analyze the following journal entry and respond in this EXACT JSON format (no markdown, no extra text):
{{
  "insight": "<2-3 sentence personalized insight about emotional patterns and growth>",
  "sentiment": "<one of: Positive | Neutral | Negative>",
  "affirmation": "<one short uplifting affirmation tailored to the entry>"
}}

Journal entry:
\"\"\"{journal_text}\"\"\"
"""
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=300
    )
    import json, re
    raw = response.choices[0].message.content.strip()
    # Extract JSON safely
    match = re.search(r'\{.*\}', raw, re.DOTALL)
    if match:
        return json.loads(match.group())
    return {"insight": raw, "sentiment": "Neutral", "affirmation": "You are doing great!"}


def analyze_mood_pattern(api_key: str, mood_history: list) -> str:
    """Return a short narrative about recent mood trends."""
    if not mood_history:
        return "Start logging your moods to receive personalized insights!"
    client = _client(api_key)
    recent = mood_history[-7:]  # Last 7 entries
    summary = "\n".join(
        f"- {m['date']} {m['time']}: score={m['score']}/10, note='{m['note']}', tags={m['tags']}"
        for m in recent
    )
    prompt = f"""You are a mental wellness analyst. Based on the following mood logs (last 7 entries), 
write a warm, encouraging 2-3 sentence pattern summary. Mention trends, triggers if visible, and one actionable tip.

Mood logs:
{summary}

Reply in plain text only, no bullet points, no markdown."""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.6,
        max_tokens=200
    )
    return response.choices[0].message.content.strip()


def get_wellness_tip(api_key: str, wellness_score: int) -> str:
    """Return a daily wellness tip based on today's score."""
    client = _client(api_key)
    prompt = f"""A person has a wellness score of {wellness_score}/100 today (based on sleep, water, exercise, meditation).
Give them ONE specific, actionable wellness tip in 1-2 sentences. Be encouraging and direct. No markdown."""
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=100
    )
    return response.choices[0].message.content.strip()