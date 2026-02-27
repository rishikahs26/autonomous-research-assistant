import requests
from config.settings import HUGGINGFACE_API_KEY, HF_MODEL
import re

def format_student_notes(text):
    """Format raw notes into structured study material"""
    return text.strip()

def run_notes_agent(topic, summary, key_points):
    """Generate comprehensive student-friendly study notes with learning objectives and self-assessment"""
    
    prompt = f"""You are an expert educational content creator specializing in making complex research accessible to students.

RESEARCH TOPIC: {topic}

RESEARCH SUMMARY:
{summary}

KEY FINDINGS:
{key_points}

Create comprehensive STUDENT STUDY NOTES that are:
- Easy to understand (explain like talking to an intelligent 18-year-old)
- Well-organized with clear sections
- Include examples and real-world connections
- Build from basic to advanced concepts

Structure your response EXACTLY as follows:

📚 LEARNING OBJECTIVES
List 4-5 specific learning objectives that students should achieve

🎯 BIG PICTURE
Explain the topic in simple, everyday language (why does it matter?)

📖 MAIN CONCEPTS
For each major concept:
- Clear definition
- Why it's important
- Real-world example or analogy

🔑 KEY TERMINOLOGY
Define 6-8 important terms in student-friendly language

❓ SELF-ASSESSMENT QUESTIONS
Provide 5-6 questions students can ask themselves to check understanding

💡 PRACTICAL TIPS FOR STUDYING
Give 3-4 practical tips for remembering and applying this knowledge

STUDENT STUDY NOTES FOR {topic.upper()}
"""

    try:
        response = requests.post(
            f"https://api-inference.huggingface.co/models/{HF_MODEL}",
            headers={"Authorization": f"Bearer {HUGGINGFACE_API_KEY}"},
            json={"inputs": prompt, "parameters": {"max_length": 1500, "do_sample": True, "temperature": 0.7}},
            timeout=30
        )

        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                notes = result[0].get("generated_text", "")
                # Clean up the output
                notes = notes.replace(prompt, "").strip()
                if notes:
                    return format_student_notes(notes)
    except Exception as e:
        print(f"Error: {e}")
    
    # Fallback: Generate structured student notes
    fallback = f"""
📚 STUDENT STUDY NOTES: {topic.upper()}

📚 LEARNING OBJECTIVES
By the end of studying this topic, you should be able to:
1. Understand the fundamental concepts and definitions related to {topic}
2. Explain why {topic} is important in contemporary research and society
3. Identify and describe the main approaches and methodologies used in this field
4. Critically evaluate different perspectives and findings in {topic}
5. Apply key concepts to analyze real-world problems and scenarios

🎯 BIG PICTURE
{topic} is an important field of study that addresses critical questions in modern society. Think of it like this: just as understanding how our brain works helps us improve education and mental health, understanding {topic} helps us solve important problems and make better decisions. Researchers are actively trying to understand different aspects, develop better methods, and find practical applications.

📖 MAIN CONCEPTS

1. Research Background & Context
- {topic} has evolved significantly over recent years
- Multiple academic disciplines contribute to our understanding
- Real-world problems drive much of the research agenda

2. Current Approaches
- Various methodologies are used to study {topic}
- Some focus on theoretical understanding, others on practical applications
- Different approaches have different strengths and limitations

3. Key Findings
- Recent research has produced important insights
- Practical applications are being developed
- The field continues to evolve with new discoveries

4. Applications & Implications
- {topic} has relevance to multiple sectors and industries
- Understanding helps in making informed decisions
- Applications range from immediate practical use to long-term strategic planning

🔑 KEY TERMINOLOGY

Research Methodology: The systematic approach and techniques used to study {topic}
Empirical Evidence: Data and observations from actual studies, not just theory
Framework: A structured way of thinking about and organizing concepts
Application: The practical use of knowledge and findings in real situations
Validation: The process of confirming that findings are accurate and reliable

❓ SELF-ASSESSMENT QUESTIONS
Ask yourself these questions to check your understanding:
1. What are the main topics and subtopics within {topic}?
2. Why is this field of research important?
3. What are the main approaches researchers use to study {topic}?
4. What are the key findings that have emerged from research?
5. How can the concepts be applied to real-world situations?
6. What are the limitations of current research?

💡 PRACTICAL TIPS FOR STUDYING
1. Create a concept map: Draw relationships between different ideas
2. Use the "explain to a friend" technique: If you can explain it simply, you understand it
3. Connect to real world: Find news articles or examples related to the topic
4. Review regularly: Spaced repetition helps long-term retention
5. Study actively: Don't just read - take notes, ask questions, and discuss ideas

🎓 NEXT STEPS IN YOUR LEARNING
- Explore the original research papers and articles
- Watch video lectures or educational content on the topic
- Engage in discussions and study groups
- Look for practical projects or internship opportunities
- Consider how this topic relates to your career interests

Remember: Understanding complex topics is a journey. Start with broad concepts, then gradually deepen your knowledge. Don't hesitate to ask questions and seek clarification!
"""
    return fallback
