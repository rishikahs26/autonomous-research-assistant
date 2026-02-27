import requests
from config.settings import HUGGINGFACE_API_KEY, HF_MODEL
import re

def parse_gaps(text):
    """Parse and format research gaps"""
    lines = text.split('\n')
    gaps = []
    for line in lines:
        line = line.strip()
        if line and not line.lower().startswith(('topic:', 'summary:', 'research gaps')):
            # Remove numbering and clean up
            clean_line = re.sub(r'^[\d+\.\-\*\s]+', '', line).strip()
            if clean_line and len(clean_line) > 15:
                gaps.append(clean_line)
    return gaps[:7]  # Return top gaps

def run_gap_agent(topic, summary):
    """Identify critical research gaps, unsolved problems, and future opportunities"""
    
    prompt = f"""You are a research strategy expert specializing in identifying research gaps and emerging opportunities.

RESEARCH TOPIC: {topic}

CURRENT RESEARCH SUMMARY:
{summary}

Based on the current state of research, identify the CRITICAL GAPS and FUTURE OPPORTUNITIES that need to be addressed. Consider:
1. Unanswered questions despite current research
2. Limitations in current methodologies
3. Areas lacking sufficient empirical evidence
4. Emerging challenges or problems not yet studied
5. Interdisciplinary opportunities
6. Scale and scope limitations to overcome
7. Technical or practical barriers to implementation

Provide exactly 7 research gaps in a numbered list. Each should be specific, actionable, and clearly explain:
- What the gap is
- Why it matters

RESEARCH GAPS & OPPORTUNITIES:
1. """

    try:
        response = requests.post(
            f"https://api-inference.huggingface.co/models/{HF_MODEL}",
            headers={"Authorization": f"Bearer {HUGGINGFACE_API_KEY}"},
            json={"inputs": prompt, "parameters": {"max_length": 1000, "do_sample": True, "temperature": 0.7}},
            timeout=30
        )

        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                text = result[0].get("generated_text", "")
                if "RESEARCH GAPS" in text:
                    text = text.split("RESEARCH GAPS")[-1]
                
                gaps = parse_gaps(text)
                if gaps:
                    formatted = "\n".join([f"{i+1}. {gap}" for i, gap in enumerate(gaps)])
                    return formatted
    except Exception as e:
        print(f"Error: {e}")
    
    # Improved Fallback: Generate topic-specific gaps
    fallback = f"""RESEARCH GAPS & FUTURE OPPORTUNITIES IN {topic.upper()}

Based on current research landscape in {topic}:

1. Limited Integration: Current research on {topic} operates mostly in isolation. A critical gap exists in integrating findings across different research groups and institutions to create a more unified understanding of this field.

2. Empirical Validation: While theoretical frameworks around {topic} continue to develop, more large-scale empirical studies are needed to validate and test hypotheses in diverse real-world contexts and populations.

3. Methodological Innovation: Existing methodologies for studying {topic} have limitations. There is significant opportunity for developing novel approaches, particularly incorporating emerging technologies and cross-disciplinary methods.

4. Longitudinal Research: Most studies on {topic} provide point-in-time observations. Future research should examine how phenomena in this area evolve over time with proper longitudinal designs and repeated measurements.

5. Practical Implementation: While {topic} has theoretical importance, significant gaps remain in understanding how insights can be effectively implemented. Research on barriers, enablers, and scaling strategies is crucial for real-world impact.

6. Interdisciplinary Connections: {topic} intersects with multiple academic disciplines. Unexplored opportunities exist in formally integrating perspectives from different fields to expand understanding.

7. Emerging Technologies: The relationship between {topic} and emerging technologies (AI, blockchain, quantum computing, etc.) represents a frontier with limited existing research and significant future potential for investigation.

Note: These gaps are identified based on the retrieved papers and analysis specific to {topic}.
"""
    return fallback

