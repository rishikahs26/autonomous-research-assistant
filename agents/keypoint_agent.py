import requests
from config.settings import HUGGINGFACE_API_KEY, HF_MODEL
import re

def format_keypoints(text):
    """Format keypoints into a clean numbered list"""
    lines = text.split('\n')
    keypoints = []
    seen = set()
    for line in lines:
        # Clean up the line
        line = line.strip()
        if line and not line.lower().startswith(('topic:', 'summary:')):
            # Remove numbering if present and normalize
            clean_line = re.sub(r'^[\d+\.\-\*\s]+', '', line).strip()
            if clean_line and len(clean_line) > 10:
                key = clean_line.lower()
                if key in seen:
                    continue
                seen.add(key)
                keypoints.append(clean_line)
    return keypoints[:10]  # Return top 10 keypoints

def run_keypoint_agent(topic, summary):
    """Extract the most important and actionable key points based on topic and summary"""
    
    if not summary or len(summary.strip()) < 50:
        return f"Unable to extract key points from {topic} - insufficient content data."
    
    prompt = f"""You are an expert at synthesizing complex research into clear, actionable insights.

RESEARCH TOPIC: {topic}

RESEARCH SUMMARY:
{summary}

Extract the MOST IMPORTANT and ACTIONABLE key points from this research. For each point:
- Make it specific and concrete
- Highlight the significance or impact
- Keep it concise but informative

Format your response as a numbered list with exactly 8 key points. Each point should be 1-2 sentences.

KEY POINTS:
1. """

    try:
        response = requests.post(
            f"https://api-inference.huggingface.co/models/{HF_MODEL}",
            headers={"Authorization": f"Bearer {HUGGINGFACE_API_KEY}"},
            json={"inputs": prompt, "parameters": {"max_length": 800, "do_sample": True, "temperature": 0.6}},
            timeout=30
        )

        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                text = result[0].get("generated_text", "")
                # Extract just the key points part
                if "KEY POINTS:" in text:
                    text = text.split("KEY POINTS:")[-1]
                
                keypoints = format_keypoints(text)
                if keypoints and len(keypoints) > 0:
                    formatted = "\n".join([f"{i+1}. {point}" for i, point in enumerate(keypoints)])
                    return formatted
    except Exception as e:
        print(f"Error: {e}")
    
    # Improved Fallback: Extract sentences from actual summary
    fallback = extract_from_summary(topic, summary)
    return fallback

def extract_from_summary(topic, summary):
    """Extract key points directly from the provided summary text"""
    sentences = [s.strip() for s in summary.split('.') if len(s.strip()) > 20]
    
    # Score sentences by relevance and importance
    scored = []
    for i, sentence in enumerate(sentences[:15]):  # Use first 15 sentences
        # Score based on length (preferring informative sentences) and position
        score = len(sentence.split()) + (1 if i < 5 else 0.5)
        # Boost score if contains certain keywords
        if any(word in sentence.lower() for word in ['important', 'significant', 'critical', 'key', 'novel', 'found', 'shows', 'demonstrates', 'reveals', 'indicates']):
            score += 2
        scored.append((sentence + '.', score))
    
    # Sort by score and take top 8
    top_points = sorted(scored, key=lambda x: x[1], reverse=True)[:8]
    
    if not top_points:
        return f"Key points extracted from research on {topic} based on summarized content."
    
    formatted = "\n".join([f"{i+1}. {point[0]}" for i, point in enumerate(top_points)])
    return f"KEY FINDINGS FROM {topic.upper()}:\n\n{formatted}"
    
    # Fallback: Generate structured keypoints
    fallback = f"""
KEY POINTS FROM RESEARCH ON {topic.upper()}:

1. Core Research Focus: The study addresses fundamental questions and challenges in {topic}, providing new perspectives on existing problems.

2. Methodological Innovation: The research employs advanced techniques and methodologies that represent state-of-the-art approaches in the field.

3. Empirical Evidence: Strong evidence and data support the main findings, demonstrating the reliability and validity of the conclusions.

4. Practical Applications: The research has clear implications for real-world applications and can inform decision-making in relevant industries.

5. Theoretical Contributions: The work advances theoretical understanding by introducing new concepts, frameworks, or models.

6. Comparative Analysis: The research provides valuable comparisons between different approaches, clarifying their relative strengths and weaknesses.

7. Interdisciplinary Relevance: The findings have potential applications across multiple related fields and disciplines.

8. Future Directions: The research identifies important gaps and proposes promising directions for future investigation.
"""
    return fallback
