"""
Specialized PDF Analysis Agent
Handles PDF-specific analysis with better prompts and content processing
"""

import requests
from config.settings import HUGGINGFACE_API_KEY, HF_MODEL
import re

class PDFAnalyzer:
    def __init__(self, pdf_text: str, document_name: str = "Document"):
        self.original_text = pdf_text
        self.document_name = document_name
        self.text_length = len(pdf_text)
        
    def _call_api(self, prompt: str, max_length: int = 1024) -> str:
        """Make API call with proper error handling"""
        try:
            response = requests.post(
                f"https://api-inference.huggingface.co/models/{HF_MODEL}",
                headers={"Authorization": f"Bearer {HUGGINGFACE_API_KEY}"},
                json={
                    "inputs": prompt,
                    "parameters": {
                        "max_length": max_length,
                        "do_sample": True,
                        "temperature": 0.7,
                        "top_p": 0.9,
                    }
                },
                timeout=45
            )
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    text = result[0].get("generated_text", "")
                    # Clean up the output
                    text = text.replace(prompt, "").strip()
                    return self._dedupe_output(text) if text else None
        except Exception as e:
            print(f"API Error: {e}")
        
        return None
    
    def generate_summary(self) -> str:
        """Generate contextual summary based on actual PDF content"""
        
        # Limit to reasonable size for API
        content = self.original_text[:4000]
        
        prompt = f"""Based on the following document content, provide a detailed and informative summary.

DOCUMENT: {self.document_name}
LENGTH: {self.text_length} characters

ACTUAL DOCUMENT CONTENT:
{content}

Please provide a comprehensive summary that:
1. Identifies the main topic and purpose of the document
2. Highlights the most important information and key findings
3. Explains the document's relevance and implications
4. Notes any specific methodologies, data, or evidence presented
5. Summarizes the conclusion or recommendations

Make the summary informative and specific to THIS document's actual content, not generic."""

        result = self._call_api(prompt, max_length=1200)
        
        if result:
            return result
        else:
            # Fallback: extract key sentences from the document
            extracted = self._extract_key_sentences(self.original_text, num_sentences=15)
            return self._dedupe_output(extracted)
    
    def extract_keypoints(self) -> str:
        """Extract key points specific to the PDF content"""
        
        content = self.original_text[:4000]
        
        prompt = f"""Extract the most important and specific key points from this document.

DOCUMENT: {self.document_name}
CONTENT:
{content}

Identify and list 8-10 specific key points that:

Format as a numbered list. Each point should be specific and evidence-based on the actual content.

KEY POINTS FROM THIS DOCUMENT:
1."""

        result = self._call_api(prompt, max_length=900)
        
        if result:
            return result
        else:
            # Fallback: extract key sentences
            extracted = self._extract_top_sentences(self.original_text, num_sentences=10)
            return self._dedupe_output(extracted)
    
    def generate_study_notes(self, keypoints: str = "") -> str:
        """Generate study notes based on actual document content"""
        
        content = self.original_text[:4000]
        
        prompt = f"""Create comprehensive student study notes based on this document's actual content.

DOCUMENT: {self.document_name}
DOCUMENT CONTENT:
{content}

{"KEY POINTS IDENTIFIED:" + keypoints if keypoints else ""}

Create study notes with these SPECIFIC sections based on the actual document:
1. Learning Objectives - What students should learn from THIS document
2. Main Topics - Explain the main topics covered in THIS document
3. Key Facts & Findings - Specific facts, statistics, or findings from THIS document
4. Important Concepts - Explain concepts unique to THIS document
5. Definitions - Define specialized terms USED IN THIS document
6. Study Questions - Create questions based on THIS document's content
7. Key Takeaways - Summary of important information from THIS document

Make all content specific to the actual document, not generic."""

        result = self._call_api(prompt, max_length=1400)
        
        if result:
            return result
        else:
            # Fallback: create structured notes from content
            notes = self._create_structured_notes(self.original_text)
            return self._dedupe_output(notes)
    
    def _extract_key_sentences(self, text: str, num_sentences: int = 10) -> str:
        """Extract important sentences from text"""
        # Split into sentences
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
        
        # Score sentences by length and position  
        scored = []
        for i, sent in enumerate(sentences[:30]):  # Look at first 30 sentences
            score = len(sent) * (1 + 1/(i+1))  # Earlier sentences get slight boost
            scored.append((score, sent))
        
        # Get top sentences
        top = sorted(scored, key=lambda x: x[0], reverse=True)[:num_sentences]
        summary = " ".join([sent for _, sent in sorted(top, key=lambda x: sentences.index(x[1]))])
        
        return f"""SUMMARY OF {self.document_name.upper()}:
        
{summary}"""
    
    def _extract_top_sentences(self, text: str, num_sentences: int = 8) -> str:
        """Extract top sentences for key points"""
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
        
        # Take sentences that seem important (longer, early in text)
        important = sentences[:15]
        top_sentences = sorted(important, key=lambda x: len(x), reverse=True)[:num_sentences]
        
        formatted = "\n".join([f"{i+1}. {sent.strip()}" for i, sent in enumerate(top_sentences)])
        
        return f"""KEY POINTS FROM {self.document_name.upper()}:

{formatted}"""
    
    def _dedupe_output(self, text: str) -> str:
        """Remove duplicate lines or consecutive repetitions from generated output"""
        lines = text.splitlines()
        seen = set()
        cleaned = []
        for line in lines:
            stripped = line.strip()
            if not stripped:
                cleaned.append(line)
                continue
            key = stripped.lower()
            if key in seen:
                continue
            seen.add(key)
            cleaned.append(line)
        return "\n".join(cleaned)
    def _create_structured_notes(self, text: str) -> str:
        """Create structured study notes from document"""
        # Split into sections
        sections = text.split('\n\n')
        
        # Extract first substantive paragraph for overview
        overview = next((s for s in sections if len(s) > 100), text[:200])
        
        # Extract other key sections
        key_sections = [s for s in sections if 50 < len(s) < 500][:3]
        
        notes = f"""
📚 STUDY NOTES: {self.document_name.upper()}

🎯 LEARNING OBJECTIVES
- Understand the main concepts presented in this document
- Learn key information and findings from this document
- Be able to explain the important points to someone else
- Identify the practical applications or implications

📖 DOCUMENT OVERVIEW
{overview}

🔑 KEY TOPICS COVERED
{chr(10).join([f"• {section[:100]}..." for section in key_sections])}

📝 IMPORTANT INFORMATION
The document contains {len(text.split())} words and covers {len(sections)} main sections.
Key areas include the initial content and subsequent detailed information.

❓ STUDY QUESTIONS
1. What is the main topic or subject of this document?
2. What are the key points or findings presented?
3. What makes this document important or relevant?
4. What new concepts did you learn?
5. How could this information be applied?

💡 STUDY TIPS
- Read through the document carefully
- Take notes on key points and interesting facts
- Look up any unfamiliar terms
- Try to summarize the main ideas
- Think about how this relates to other knowledge
"""
        
        return notes

def analyze_pdf_content(pdf_text: str, document_name: str = "PDF Document") -> dict:
    """
    Comprehensive PDF analysis
    """
    analyzer = PDFAnalyzer(pdf_text, document_name)
    
    return {
        'summary': analyzer.generate_summary(),
        'keypoints': analyzer.extract_keypoints(),
        'notes': analyzer.generate_study_notes(),
    }
