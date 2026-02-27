"""
Utility functions for processing and formatting generated content
"""

import re
from typing import List, Dict, Any

def clean_text(text: str) -> str:
    """Remove extra whitespace and clean up text"""
    # Remove multiple spaces
    text = re.sub(r'\s+', ' ', text)
    # Remove leading/trailing whitespace
    text = text.strip()
    return text

def extract_numbered_list(text: str) -> List[str]:
    """Extract items from a numbered list"""
    # Match patterns like "1.", "1)", "1:" etc.
    pattern = r'^\s*\d+[\.\)\:]\s*(.+)$'
    items = []
    for line in text.split('\n'):
        match = re.match(pattern, line)
        if match:
            items.append(match.group(1).strip())
    return items

def format_as_markdown_list(items: List[str], bullet_style: str = '-') -> str:
    """Format a list as markdown"""
    return '\n'.join([f"{bullet_style} {item}" for item in items if item.strip()])

def split_into_paragraphs(text: str, min_length: int = 50) -> List[str]:
    """Split text into meaningful paragraphs"""
    lines = text.split('\n')
    paragraphs = []
    current = []
    
    for line in lines:
        line = line.strip()
        if line:
            current.append(line)
        else:
            if current:
                para = ' '.join(current)
                if len(para) > min_length:
                    paragraphs.append(para)
                current = []
    
    if current:
        para = ' '.join(current)
        if len(para) > min_length:
            paragraphs.append(para)
    
    return paragraphs

def extract_key_phrases(text: str, num_phrases: int = 8) -> List[str]:
    """Extract key phrases from text (simple approach)"""
    # Split by common delimiters
    phrases = re.split(r'[,;\.!?]', text)
    # Clean and filter
    phrases = [p.strip() for p in phrases if 15 < len(p.strip()) < 200]
    # Remove duplicates while preserving order
    seen = set()
    unique = []
    for phrase in phrases:
        if phrase.lower() not in seen:
            seen.add(phrase.lower())
            unique.append(phrase)
    
    return unique[:num_phrases]

def format_with_section_headers(sections: Dict[str, str]) -> str:
    """Format content with section headers"""
    output = []
    for header, content in sections.items():
        output.append(f"\n{'='*60}")
        output.append(f"📌 {header.upper()}")
        output.append(f"{'='*60}\n")
        output.append(content)
        output.append("\n")
    
    return ''.join(output)

def truncate_text(text: str, max_length: int = 500, suffix: str = "...") -> str:
    """Truncate text to max length, breaking at word boundaries"""
    if len(text) <= max_length:
        return text
    
    truncated = text[:max_length]
    # Find last space before max_length
    last_space = truncated.rfind(' ')
    if last_space > max_length // 2:  # Only break if we found space reasonably close
        truncated = truncated[:last_space]
    
    return truncated + suffix

def highlight_important_terms(text: str, terms: List[str]) -> str:
    """Highlight important terms in text"""
    result = text
    for term in terms:
        # Case-insensitive replacement with highlighting
        pattern = re.compile(re.escape(term), re.IGNORECASE)
        result = pattern.sub(f"**{term}**", result)
    return result

def structure_research_output(
    summary: str, 
    keypoints: str, 
    gaps: str, 
    notes: str
) -> Dict[str, str]:
    """Structure all outputs into organized dictionary"""
    return {
        'summary': summary,
        'keypoints': keypoints,
        'research_gaps': gaps,
        'student_notes': notes
    }

def validate_content_quality(text: str) -> Dict[str, Any]:
    """Check quality metrics of generated content"""
    metrics = {
        'length': len(text),
        'word_count': len(text.split()),
        'sentence_count': len(re.split(r'[.!?]+', text)),
        'avg_sentence_length': len(text.split()) / max(1, len(re.split(r'[.!?]+', text))),
        'has_structure': any(text.count(char) > 3 for char in ['•', '-', '*', '1', '2', '3']),
        'readability_score': 'good' if 50 < len(text.split()) / max(1, len(re.split(r'[.!?]+', text))) < 30 else 'check'
    }
    return metrics
