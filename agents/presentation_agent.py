import requests
from config.settings import HUGGINGFACE_API_KEY, HF_MODEL

def run_presentation_agent(topic, summary, gaps):
    prompt = f"""Create 8 structured presentation slides.
Topic: {topic}
Summary: {summary}
Gaps: {gaps}

Format as slide titles and bullet points."""

    response = requests.post(
        f"https://api-inference.huggingface.co/models/{HF_MODEL}",
        headers={"Authorization": f"Bearer {HUGGINGFACE_API_KEY}"},
        json={"inputs": prompt, "parameters": {"max_length": 1024}},
        timeout=30
    )

    if response.status_code == 200:
        result = response.json()
        if isinstance(result, list) and len(result) > 0:
            return result[0].get("generated_text", "Unable to generate slides")
    return "Unable to generate slides"

