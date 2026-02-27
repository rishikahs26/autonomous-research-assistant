"""
PDF Analysis Module
Handles all PDF-related processing and analysis
"""

import re
from typing import Dict, List, Tuple, Any
from tools.pdf_reader import extract_pdf_text

def parse_pdf_structure(text: str, max_lines: int = 500) -> Tuple[str, List[str]]:
    """
    Parse PDF text and extract structure
    Returns: (cleaned_text, paragraphs)
    """
    # Clean up the text
    lines = text.split('\n')
    cleaned_lines = []
    seen = set()

    # remove duplicates/fragments that often appear when PDF headers/footers repeat
    for line in lines:
        line = line.strip()
        if line and len(line) > 3:  # Remove very short lines
            key = line.lower()
            if key in seen:
                continue
            seen.add(key)
            cleaned_lines.append(line)
    
    # Join and split into paragraphs
    text = '\n'.join(cleaned_lines)
    
    # Split into paragraphs (by double newlines or significant breaks)
    paragraphs = re.split(r'\n\s*\n', text)
    paragraphs = [p.strip() for p in paragraphs if len(p.strip()) > 20]
    
    cleaned_text = '\n\n'.join(paragraphs)
    
    return cleaned_text, paragraphs

def extract_sections(text: str) -> Dict[str, str]:
    """
    Try to identify major sections in the PDF
    """
    sections = {}
    
    # Common section patterns
    section_patterns = {
        'abstract': r'(?:abstract|summary|overview)[\:\s]*(.+?)(?=\n\n|\nintroduction|$)',
        'introduction': r'(?:introduction|background)[\:\s]*(.+?)(?=\n\n|\nmethods?|$)',
        'methods': r'(?:method|methodology|approach)[\:\s]*(.+?)(?=\n\n|\nresults?|$)',
        'results': r'(?:results?|findings)[\:\s]*(.+?)(?=\n\n|\ndiscussion|$)',
        'conclusion': r'(?:conclusion|conclusions?|summary)[\:\s]*(.+?)(?=\n\n|\nreferences?|$)',
    }
    
    for section_name, pattern in section_patterns.items():
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if match:
            content = match.group(1).strip()
            if len(content) > 50:
                sections[section_name] = content[:500]
    
    return sections

def get_text_statistics(text: str) -> Dict[str, int]:
    """
    Calculate statistics about the PDF text
    """
    words = text.split()
    sentences = re.split(r'[.!?]+', text)
    
    stats = {
        'total_characters': len(text),
        'total_words': len(words),
        'total_sentences': len([s for s in sentences if s.strip()]),
        'unique_words': len(set(word.lower() for word in words if len(word) > 3)),
        'total_paragraphs': len(re.split(r'\n\s*\n', text)),
        'avg_word_length': sum(len(w) for w in words) / len(words) if words else 0,
    }
    
    return stats

def format_statistics(stats: Dict[str, int]) -> str:
    """Format statistics as readable text"""
    return f"""
📊 DOCUMENT STATISTICS
{'='*50}
Total Characters: {stats['total_characters']:,}
Total Words: {stats['total_words']:,}
Total Sentences: {stats['total_sentences']}
Total Paragraphs: {stats['total_paragraphs']}
Unique Words: {stats['unique_words']:,}
Average Word Length: {stats['avg_word_length']:.1f} characters
Reading Time (approx): ~{max(1, stats['total_words'] // 200)} minutes
"""

def prepare_pdf_for_analysis(text: str) -> Dict[str, Any]:
    """
    Prepare PDF text for comprehensive analysis
    """
    cleaned_text, paragraphs = parse_pdf_structure(text)
    sections = extract_sections(text)
    stats = get_text_statistics(cleaned_text)
    
    # Get key excerpt (first substantial paragraph)
    excerpt = paragraphs[0] if paragraphs else text[:300]
    
    return {
        'full_text': cleaned_text,
        'paragraphs': paragraphs,
        'sections': sections,
        'statistics': stats,
        'excerpt': excerpt,
        'length': len(cleaned_text),
        'is_long_document': len(paragraphs) > 10,
    }

def truncate_for_api(text: str, max_tokens: int = 2000) -> str:
    """
    Truncate text intelligently for API processing
    Tries to keep complete sentences and paragraphs
    """
    if len(text) <= max_tokens * 4:  # Rough estimate: 1 token ≈ 4 chars
        return text
    
    # First cut at max_tokens
    char_limit = max_tokens * 4
    truncated = text[:char_limit]
    
    # Find the last period/sentence boundary
    last_period = truncated.rfind('.')
    last_newline = truncated.rfind('\n\n')
    
    # Use whichever is further back but still substantial
    if last_period > char_limit * 0.7:
        truncated = text[:last_period + 1]
    elif last_newline > char_limit * 0.7:
        truncated = text[:last_newline]
    
    return truncated

def generate_pdf_analysis_prompt(text: str, analysis_type: str) -> str:
    """
    Generate optimized prompts for different PDF analysis types
    """
    
    prompts = {
        'summary': f"""You are an expert document analyst. Analyze this PDF content and provide a comprehensive summary.

DOCUMENT CONTENT:
{text[:2000]}

Please provide:
1. Main topic and document type
2. Key themes and concepts
3. Most important findings or information
4. Practical implications or applications
5. Overall significance

Make it well-structured and easy to understand.""",
        
        'keypoints': f"""You are an expert at identifying critical information. Extract the most important key points from this document.

DOCUMENT CONTENT:
{text[:2000]}

Identify and list 8-10 key points that:
- Are the most important takeaways
- Stand alone as complete thoughts
- Represent the core information
- Are relevant to someone wanting to understand the document quickly

KEY POINTS:
1. """,
        
        'notes': f"""You are an expert educator. Create comprehensive student study notes from this document.

DOCUMENT CONTENT:
{text[:2000]}

Create study notes with:
- Learning Objectives (what students will understand)
- Main Ideas (explained simply)
- Key Definitions
- Important Facts and Statistics
- Discussion Questions
- Practice Problems (if applicable)

Make it suitable for students to learn from.""",
    }
    
    return prompts.get(analysis_type, prompts['summary'])
