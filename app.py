import streamlit as st
from agents.researcher_agent import run_researcher_agent
from agents.summarizer_agent import run_summarizer_agent
from agents.gap_agent import run_gap_agent
from agents.presentation_agent import run_presentation_agent
from agents.keypoint_agent import run_keypoint_agent
from agents.notes_agent import run_notes_agent
from agents.pdf_analysis_agent import analyze_pdf_content
from tools.ppt_generator import generate_ppt_presentation
from tools.pdf_reader import extract_pdf_text
from tools.pdf_processor import (
    prepare_pdf_for_analysis,
    format_statistics,
    truncate_for_api,
    generate_pdf_analysis_prompt
)
import os

def format_papers_nicely(papers):
    """Format papers into beautiful HTML point format"""
    if not papers or (isinstance(papers, dict) and not any(papers.values())):
        return "<p style='color: #fa709a; font-size: 1.05em;'>📭 No papers found. Try a different search term.</p>"
    
    html = "<div style='line-height: 2; color: rgba(255, 255, 255, 0.95);'>"
    
    if isinstance(papers, dict):
        for source, papers_list in papers.items():
            if papers_list:
                # Source header
                source_names = {
                    "arxiv": "📖 ArXiv Database",
                    "semantic_scholar": "🔬 Semantic Scholar Database"
                }
                source_name = source_names.get(source, source.title())
                
                html += f"<h4 style='color: #4facfe; margin-top: 20px; margin-bottom: 15px; font-size: 1.2em;'>{source_name}</h4>"
                
                for i, paper in enumerate(papers_list, 1):
                    if isinstance(paper, dict):
                        title = paper.get('title', 'Unknown Title')
                        abstract = paper.get('abstract', '')[:150] + ('...' if len(paper.get('abstract', '')) > 150 else '')
                        year = paper.get('year', '')
                        link = paper.get('link', '')
                        
                        html += f"""
                        <div style='background: linear-gradient(135deg, rgba(79, 172, 254, 0.1) 0%, rgba(100, 200, 255, 0.08) 100%); 
                        padding: 15px; margin-bottom: 15px; border-radius: 10px; border-left: 3px solid #4facfe;'>
                            <p style='margin: 5px 0; font-weight: 600; color: #4facfe; font-size: 1.05em;'>
                                📄 {i}. {title}
                            </p>
                            <p style='margin: 8px 0 5px 0; color: rgba(255, 255, 255, 0.8); font-size: 0.95em; font-style: italic;'>
                                {abstract}
                            </p>
                        """
                        
                        if year:
                            html += f"<p style='margin: 5px 0; color: rgba(67, 233, 123, 0.9); font-size: 0.9em;'>📅 Year: {year}</p>"
                        
                        if link:
                            html += f"<p style='margin: 5px 0; color: rgba(79, 172, 254, 0.9); font-size: 0.9em;'>🔗 <a href='{link}' target='_blank' style='color: #4facfe; text-decoration: none;'>View Paper</a></p>"
                        
                        html += "</div>"
    
    html += "</div>"
    return html

# Page Configuration with beautiful theme
st.set_page_config(
    page_title="🔬 Autonomous Research Assistant",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for beautiful UI/UX with animations and eye-catching design
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700;800&family=Inter:wght@400;500;600&display=swap');
    
    * {
        font-family: 'Poppins', sans-serif;
    }
    
    /* Root colors - vibrant and modern */
    :root {
        --primary-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        --secondary-gradient: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        --tertiary-gradient: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        --quaternary-gradient: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
        --danger-gradient: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
    }
    
    /* Main background */
    .main {
        background: linear-gradient(135deg, #0f0f1e 0%, #1a1a3e 50%, #0f0f1e 100%);
        padding: 2rem;
        color: #fff;
    }
    
    /* Streamlit container styling */
    [data-testid="stMainBlockContainer"] {
        background: linear-gradient(180deg, #0f0f1e 0%, #1a1a3e 50%, #0f0f1e 100%);
        padding: 0;
    }
    
    /* Side bar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a3e 0%, #2d2d5f 100%) !important;
        box-shadow: 2px 0 20px rgba(102, 126, 234, 0.2);
    }
    
    /* Header styling */
    .header-title {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        padding: 50px 40px;
        border-radius: 25px;
        color: white;
        margin-bottom: 40px;
        box-shadow: 0 20px 60px rgba(102, 126, 234, 0.4);
        position: relative;
        overflow: hidden;
        animation: slideInDown 0.8s ease-out;
    }
    
    .header-title::before {
        content: '';
        position: absolute;
        top: -50%;
        right: -50%;
        width: 500px;
        height: 500px;
        background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
        animation: float 6s ease-in-out infinite;
    }
    
    .header-title h1 {
        font-size: 3.5em;
        font-weight: 800;
        margin: 0;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
        letter-spacing: -1px;
        position: relative;
        z-index: 1;
    }
    
    .header-title p {
        font-size: 1.3em;
        margin-top: 10px;
        opacity: 0.95;
        position: relative;
        z-index: 1;
    }
    
    /* Animations */
    @keyframes slideInDown {
        from {
            opacity: 0;
            transform: translateY(-30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes float {
        0%, 100% { transform: translateY(0px) rotate(0deg); }
        50% { transform: translateY(20px) rotate(5deg); }
    }
    
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.7; }
    }
    
    @keyframes shimmer {
        0% { background-position: -1000px 0; }
        100% { background-position: 1000px 0; }
    }
    
    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    /* Buttons styling */
    .stButton button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border-radius: 15px !important;
        padding: 12px 30px !important;
        font-weight: 700 !important;
        border: none !important;
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4) !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        font-size: 1.1em !important;
        letter-spacing: 0.5px !important;
    }
    
    .stButton button:hover {
        box-shadow: 0 12px 35px rgba(102, 126, 234, 0.6) !important;
        transform: translateY(-3px) !important;
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%) !important;
    }
    
    .stButton button:active {
        transform: translateY(-1px) !important;
    }
    
    /* Result container with better styling */
    .result-container {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.05) 0%, rgba(102, 126, 234, 0.1) 100%);
        border-radius: 20px;
        padding: 25px;
        margin: 20px 0;
        border: 1px solid rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        box-shadow: 0 8px 32px rgba(31, 38, 135, 0.2);
        animation: fadeInUp 0.6s ease-out;
    }
    
    /* Tabs styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 20px;
        background: transparent;
    }
    
    .stTabs [data-baseweb="tab"] {
        padding: 15px 25px;
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.2) 0%, rgba(240, 147, 251, 0.2) 100%);
        border-radius: 12px 12px 0 0;
        border: 1px solid rgba(255, 255, 255, 0.1);
        color: rgba(255, 255, 255, 0.7);
        font-weight: 600;
        transition: all 0.3s ease;
        cursor: pointer;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.3) 0%, rgba(240, 147, 251, 0.3) 100%);
        transform: translateY(-2px);
    }
    
    /* Text input styling */
    .stTextInput input {
        background: rgba(255, 255, 255, 0.1) !important;
        border: 2px solid rgba(102, 126, 234, 0.3) !important;
        border-radius: 12px !important;
        color: white !important;
        padding: 12px 16px !important;
        font-size: 1.1em !important;
        transition: all 0.3s ease !important;
    }
    
    .stTextInput input:focus {
        border: 2px solid #667eea !important;
        box-shadow: 0 0 20px rgba(102, 126, 234, 0.4) !important;
        background: rgba(255, 255, 255, 0.15) !important;
    }
    
    /* File uploader styling */
    .stFileUploader {
        background: linear-gradient(135deg, rgba(240, 147, 251, 0.1) 0%, rgba(245, 87, 108, 0.1) 100%);
        border: 2px dashed rgba(240, 147, 251, 0.5);
        border-radius: 15px;
    }
    
    /* Metric cards */
    .stMetric {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.05) 0%, rgba(102, 126, 234, 0.1) 100%);
        border-radius: 15px;
        padding: 15px;
        border: 1px solid rgba(102, 126, 234, 0.2);
    }
    
    /* Subheader styling */
    .subheader {
        color: white !important;
        font-weight: 700 !important;
        font-size: 1.8em !important;
        background: linear-gradient(135deg, #667eea 0%, #f093fb 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 20px !important;
    }
    
    /* Text styling */
    h1, h2, h3, h4, h5, h6 {
        color: white !important;
    }
    
    .markdown-text {
        color: rgba(255, 255, 255, 0.9) !important;
        line-height: 1.8;
    }
    
    /* Success/Info/Error messages */
    .stSuccess {
        background: linear-gradient(135deg, rgba(67, 233, 123, 0.2) 0%, rgba(56, 249, 215, 0.2) 100%) !important;
        border-left: 4px solid #43e97b !important;
        border-radius: 10px !important;
        color: #43e97b !important;
    }
    
    .stInfo {
        background: linear-gradient(135deg, rgba(79, 172, 254, 0.2) 0%, rgba(0, 242, 254, 0.2) 100%) !important;
        border-left: 4px solid #4facfe !important;
        border-radius: 10px !important;
        color: #4facfe !important;
    }
    
    .stError {
        background: linear-gradient(135deg, rgba(250, 112, 154, 0.2) 0%, rgba(254, 225, 64, 0.2) 100%) !important;
        border-left: 4px solid #fa709a !important;
        border-radius: 10px !important;
        color: #fa709a !important;
    }
    
    .stWarning {
        background: linear-gradient(135deg, rgba(245, 87, 108, 0.2) 0%, rgba(240, 147, 251, 0.2) 100%) !important;
        border-left: 4px solid #f5576c !important;
        border-radius: 10px !important;
        color: #f5576c !important;
    }
    
    /* Spinner and loading */
    .stSpinner {
        color: #667eea !important;
    }
    
    /* Card effect */
    .card {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.05) 0%, rgba(102, 126, 234, 0.1) 100%);
        border-radius: 15px;
        padding: 20px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
        animation: fadeInUp 0.6s ease-out;
    }
    
    .card:hover {
        border-color: rgba(102, 126, 234, 0.5);
        box-shadow: 0 10px 40px rgba(102, 126, 234, 0.2);
        transform: translateY(-5px);
    }
    
    /* Feature box */
    .feature-box {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(240, 147, 251, 0.1) 100%);
        padding: 25px;
        border-radius: 15px;
        border: 2px solid rgba(102, 126, 234, 0.3);
        text-align: center;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
    }
    
    .feature-box:hover {
        transform: translateY(-10px);
        box-shadow: 0 15px 40px rgba(102, 126, 234, 0.3);
        border-color: #667eea;
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.2) 0%, rgba(240, 147, 251, 0.2) 100%);
    }
    
    /* Footer */
    .footer {
        text-align: center;
        padding: 30px 20px;
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(240, 147, 251, 0.1) 100%);
        border-top: 2px solid rgba(102, 126, 234, 0.3);
        border-radius: 15px;
        margin-top: 50px;
        color: rgba(255, 255, 255, 0.8);
        animation: fadeInUp 0.8s ease-out;
    }
    
    .footer p {
        margin: 8px 0;
        font-size: 1em;
    }
    
    /* Mode selector */
    .stRadio {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.05) 0%, rgba(102, 126, 234, 0.1) 100%);
        padding: 20px;
        border-radius: 12px;
        border: 1px solid rgba(102, 126, 234, 0.2);
    }
    
    /* Expander styling */
    .stExpander {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.05) 0%, rgba(102, 126, 234, 0.1) 100%) !important;
        border: 1px solid rgba(102, 126, 234, 0.2) !important;
        border-radius: 12px !important;
    }
    
    /* Text area */
    .stTextArea textarea {
        background: rgba(255, 255, 255, 0.05) !important;
        border: 2px solid rgba(102, 126, 234, 0.3) !important;
        border-radius: 12px !important;
        color: white !important;
        font-family: 'Courier New', monospace !important;
    }
    
    /* Checkbox */
    .stCheckbox {
        color: rgba(255, 255, 255, 0.9) !important;
    }
    
    /* Session state animations */
    .animate-in {
        animation: fadeInUp 0.6s ease-out;
    }
    
    </style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
    <div class="header-title">
        <h1>🔬 Autonomous Research Assistant</h1>
        <p style="font-size: 1.3em; margin-top: 15px; opacity: 0.95;">✨ AI-Powered Research Analysis & Presentation Generation ✨</p>
    </div>
""", unsafe_allow_html=True)

# Divider
st.markdown("""
    <hr style="border: 2px solid rgba(102, 126, 234, 0.3); border-radius: 10px; margin: 30px 0;">
""", unsafe_allow_html=True)

# Sidebar Setup Mode
st.sidebar.markdown("""
    <div style="text-align: center; padding: 20px 0; margin-bottom: 30px;">
        <h2 style="color: #667eea; font-size: 1.8em; margin: 0;">⚙️ Mode Selection</h2>
        <p style="color: rgba(255, 255, 255, 0.6); margin-top: 10px;">Choose your analysis path</p>
    </div>
""", unsafe_allow_html=True)

mode = st.sidebar.radio(
    "Select Operation Mode:",
    ["📚 Research Mode", "📄 PDF Analysis Mode"],
    help="📚 Use Research Mode to find and analyze papers\n📄 Use PDF Analysis Mode to analyze your documents"
)

# Initialize session state
if 'research_results' not in st.session_state:
    st.session_state.research_results = None

if 'pdf_text' not in st.session_state:
    st.session_state.pdf_text = None

# ============ RESEARCH MODE ============
if mode == "📚 Research Mode":
    # Section header with animation
    st.markdown("""
        <div style="margin-top: 30px; margin-bottom: 30px;">
            <h2 style="background: linear-gradient(135deg, #667eea 0%, #f093fb 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; font-size: 2.5em; margin: 0; text-align: center;">🚀 Research Discovery & Analysis</h2>
            <p style="text-align: center; color: rgba(255, 255, 255, 0.7); margin-top: 10px; font-size: 1.1em;">Enter a topic to explore papers, extract insights, and generate presentations</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Input Section with better styling
    st.markdown("<div style='margin: 30px 0; padding: 25px; background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(240, 147, 251, 0.1) 100%); border-radius: 15px; border: 2px solid rgba(102, 126, 234, 0.3);'>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([2, 0.5, 0.7])
    with col1:
        topic = st.text_input(
            "🔍 Enter Research Topic",
            placeholder="e.g., Quantum Computing, Machine Learning, Renewable Energy...",
            help="Type a research topic to analyze"
        )
    
    with col3:
        run_research = st.button("🚀 Run Research", use_container_width=True, key="run_research_btn")
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    if run_research and topic:
        # Create a progress container with better styling
        progress_container = st.container()
        
        with progress_container:
            st.markdown("""
                <div style="padding: 20px; background: linear-gradient(135deg, rgba(67, 233, 123, 0.1) 0%, rgba(56, 249, 215, 0.1) 100%); border-radius: 15px; border: 2px solid rgba(67, 233, 123, 0.3); margin-bottom: 20px;">
                    <h3 style="color: #43e97b; margin: 0; font-size: 1.3em;">⏳ Research in Progress...</h3>
                    <p style="color: rgba(67, 233, 123, 0.8); margin-top: 10px;">This may take a moment as we search multiple sources</p>
                </div>
            """, unsafe_allow_html=True)
            
            # Step 1: Fetch Papers
            with st.spinner("📊 Fetching papers from ArXiv and Semantic Scholar..."):
                progress_bar = st.progress(20, text="📊 Searching for papers (20%)")
                papers = run_researcher_agent(topic)
                progress_bar.progress(20)
            
            # Step 2: Summarization
            with st.spinner("✍️ Summarizing research findings..."):
                progress_bar = st.progress(40, text="✍️ Analyzing content (40%)")
                summary = run_summarizer_agent(topic, papers)
                progress_bar.progress(40)
            
            # Step 3: Key Points
            with st.spinner("⭐ Extracting key points..."):
                progress_bar = st.progress(60, text="⭐ Extracting key insights (60%)")
                key_points = run_keypoint_agent(topic, summary)
                progress_bar.progress(60)
            
            # Step 4: Research Gaps
            with st.spinner("🔭 Identifying research gaps..."):
                progress_bar = st.progress(80, text="🔭 Finding research gaps (80%)")
                gaps = run_gap_agent(topic, summary)
                progress_bar.progress(80)
            
            # Step 5: Generate PPT
            with st.spinner("🎨 Generating presentation..."):
                progress_bar = st.progress(90, text="🎨 Creating PowerPoint (90%)")
                ppt_path = generate_ppt_presentation(topic, summary, gaps, "")
                progress_bar.progress(90)
            
            # Step 6: Student Notes
            with st.spinner("📖 Generating student notes..."):
                progress_bar = st.progress(99, text="📖 Creating study materials (99%)")
                student_notes = run_notes_agent(topic, summary, key_points)
            
            progress_bar.progress(100, text="✅ Analysis Complete (100%)")
            
            st.session_state.research_results = {
                "topic": topic,
                "papers": papers,
                "summary": summary,
                "key_points": key_points,
                "gaps": gaps,
                "student_notes": student_notes,
                "ppt_path": ppt_path
            }
            
            st.markdown("""
                <div style="padding: 20px; background: linear-gradient(135deg, rgba(67, 233, 123, 0.2) 0%, rgba(56, 249, 215, 0.2) 100%); border-radius: 15px; border: 2px solid rgba(67, 233, 123, 0.5); margin-top: 20px; text-align: center;">
                    <h3 style="color: #43e97b; margin: 0; font-size: 1.5em;">✅ Research Analysis Complete!</h3>
                    <p style="color: rgba(67, 233, 123, 0.9); margin-top: 10px;">Your comprehensive analysis is ready below</p>
                </div>
            """, unsafe_allow_html=True)
    
    # Display Results
    if st.session_state.research_results:
        results = st.session_state.research_results
        
        # Header showing this is based on searched topic and papers
        st.markdown(f"""
            <div style="margin: 30px 0 20px 0; padding: 15px 20px; background: linear-gradient(135deg, rgba(67, 233, 123, 0.15) 0%, rgba(56, 249, 215, 0.15) 100%); border-radius: 10px; border-left: 4px solid #43e97b;">
                <p style="color: #43e97b; margin: 0; font-weight: 600; font-size: 1.05em;">
                    ✅ All analyses below are based on your search: <span style="color: #38f9d7; font-weight: bold;">{results['topic']}</span>
                </p>
                <p style="color: rgba(67, 233, 123, 0.85); margin: 5px 0 0 0; font-size: 0.95em;">
                    Customized content generated from retrieved academic papers
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
            <div style="margin: 50px 0 30px 0;">
                <h2 style="background: linear-gradient(135deg, #667eea 0%, #f093fb 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; font-size: 2.5em; text-align: center; margin: 0;">📊 Research Analysis Results</h2>
                <p style="text-align: center; color: rgba(255, 255, 255, 0.6); margin-top: 15px; font-size: 1.1em;">Comprehensive insights for: <span style="color: #667eea; font-weight: bold;">""" + results['topic'] + """</span></p>
            </div>
        """, unsafe_allow_html=True)
        
        # Display in Tabs
        tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
            "📚 Papers", "📝 Summary", "⭐ Key Points", 
            "🔭 Research Gaps", "📖 Student Notes", "📥 Download"
        ])
        
        with tab1:
            st.markdown('<div class="result-container">', unsafe_allow_html=True)
            st.subheader("📚 Research Papers Found")
            st.markdown(f"""
                <p style="color: rgba(255, 255, 255, 0.8); font-size: 1.05em; line-height: 1.8;">
                🔎 <strong>Search Results for: {results['topic']}</strong><br>
                The following academic papers were retrieved from ArXiv and Semantic Scholar databases:
                </p>
            """, unsafe_allow_html=True)
            
            # Format and display papers nicely
            papers_html = format_papers_nicely(results["papers"])
            st.markdown(papers_html, unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        with tab2:
            st.markdown('<div class="result-container">', unsafe_allow_html=True)
            st.subheader("📝 Research Summary")
            st.markdown(f"""
                <p style="color: rgba(255, 255, 255, 0.85); font-size: 1em; margin-bottom: 15px;">
                <strong>📚 Comprehensive Analysis Based On:</strong> <span style="color: #4facfe;">{results['topic']}</span>
                </p>
                <div style="background: linear-gradient(135deg, rgba(79, 172, 254, 0.1) 0%, rgba(0, 242, 254, 0.1) 100%); padding: 20px; border-radius: 12px; border-left: 4px solid #4facfe; line-height: 1.9; color: rgba(255, 255, 255, 0.95); font-size: 1.05em;">
            """ + results["summary"].replace('\n', '<br>') + """
                </div>
            """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with tab3:
            st.markdown('<div class="result-container">', unsafe_allow_html=True)
            st.subheader("⭐ Key Points")
            st.markdown(f"""
                <p style="color: rgba(255, 255, 255, 0.85); font-size: 1em; margin-bottom: 15px;">
                <strong>🎯 Critical Findings From:</strong> <span style="color: #fa709a;">{results['topic']}</span> Research
                </p>
                <div style="background: linear-gradient(135deg, rgba(250, 112, 154, 0.1) 0%, rgba(254, 225, 64, 0.1) 100%); padding: 20px; border-radius: 12px; border-left: 4px solid #fa709a; line-height: 1.9; color: rgba(255, 255, 255, 0.95); font-size: 1.05em;">
            """ + results["key_points"].replace('\n', '<br>') + """
                </div>
            """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with tab4:
            st.markdown('<div class="result-container">', unsafe_allow_html=True)
            st.subheader("🔭 Research Gaps & Opportunities")
            st.markdown(f"""
                <p style="color: rgba(255, 255, 255, 0.85); font-size: 1em; margin-bottom: 15px;">
                <strong>🔬 Future Research Directions in:</strong> <span style="color: #43e97b;">{results['topic']}</span>
                </p>
                <div style="background: linear-gradient(135deg, rgba(67, 233, 123, 0.1) 0%, rgba(56, 249, 215, 0.1) 100%); padding: 20px; border-radius: 12px; border-left: 4px solid #43e97b; line-height: 1.9; color: rgba(255, 255, 255, 0.95); font-size: 1.05em;">
            """ + results["gaps"].replace('\n', '<br>') + """
                </div>
            """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with tab5:
            st.markdown('<div class="result-container">', unsafe_allow_html=True)
            st.subheader("📖 Student Study Notes")
            st.markdown(f"""
                <p style="color: rgba(255, 255, 255, 0.85); font-size: 1em; margin-bottom: 15px;">
                <strong>📚 Educational Materials For:</strong> <span style="color: #f093fb;">{results['topic']}</span>
                </p>
                <div style="background: linear-gradient(135deg, rgba(240, 147, 251, 0.1) 0%, rgba(100, 200, 255, 0.1) 100%); padding: 20px; border-radius: 12px; border-left: 4px solid #f093fb; line-height: 1.9; color: rgba(255, 255, 255, 0.95); font-size: 1.05em;">
            """ + results["student_notes"].replace('\n', '<br>') + """
                </div>
            """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with tab6:
            st.markdown('<div class="result-container">', unsafe_allow_html=True)
            st.subheader("📥 Download Your Files")
            st.markdown(f"""
                <p style="color: rgba(255, 255, 255, 0.8); font-size: 1.1em; margin-bottom: 20px;">
                📥 Download your complete analysis for <span style="color: #667eea; font-weight: bold;">{results['topic']}</span> in multiple formats
                </p>
            """, unsafe_allow_html=True)
            
            # PowerPoint Download
            if os.path.exists(results["ppt_path"]):
                with open(results["ppt_path"], "rb") as ppt_file:
                    st.download_button(
                        label="📊 Download PowerPoint Presentation",
                        data=ppt_file,
                        file_name=results["ppt_path"],
                        mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                        use_container_width=True
                    )
            
            # Document Summary Download
            summary_text = f"""
╔══════════════════════════════════════════════════════════════════╗
║      COMPREHENSIVE RESEARCH ANALYSIS REPORT
║      Topic: {results['topic'].upper()}
╚══════════════════════════════════════════════════════════════════╝

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📚 RESEARCH PAPERS FOUND
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{str(results['papers'])}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📝 RESEARCH SUMMARY
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{results['summary']}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⭐ KEY POINTS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{results['key_points']}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔭 RESEARCH GAPS & OPPORTUNITIES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{results['gaps']}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📖 STUDENT NOTES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{results['student_notes']}

╔══════════════════════════════════════════════════════════════════╗
║  Generated by: Autonomous Research Assistant
║  Date: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
╚══════════════════════════════════════════════════════════════════╝
            """
            st.download_button(
                label="📄 Download Complete Analysis Report",
                data=summary_text,
                file_name=f"research_analysis_{results['topic'].replace(' ', '_')}.txt",
                mime="text/plain",
                use_container_width=True
            )
            st.markdown('</div>', unsafe_allow_html=True)

# ============ PDF ANALYSIS MODE ============
else:  # PDF Analysis Mode
    st.markdown("""
        <div style="margin: 30px 0;">
            <h2 style="background: linear-gradient(135deg, #667eea 0%, #f093fb 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; font-size: 2.3em;margin: 0;">📄 PDF Analytics Hub</h2>
            <p style="color: rgba(255, 255, 255, 0.6); margin-top: 10px; font-size: 1.1em;">Upload and analyze any PDF document with AI-powered insights</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown("""
            <div style="padding: 15px; background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(240, 147, 251, 0.1) 100%); 
            border-radius: 10px; border-left: 3px solid #667eea;">
                <p style="color: rgba(255, 255, 255, 0.9); font-size: 1.05em; margin: 0;">Select your PDF file and choose from 5 powerful analysis modes</p>
            </div>
        """, unsafe_allow_html=True)
    with col2:
        if st.button("ℹ️ How to use", key="pdf_help_btn"):
            st.info(
                """
                **PDF Analysis Features:**
                🔹 **Raw Text** - View content & document statistics
                🔹 **Key Insights** - Extract important takeaways
                🔹 **Study Notes** - Generate learning materials
                🔹 **Summary** - Get comprehensive overview
                🔹 **Download** - Export all analyses
                """
            )
    
    # File uploader with styled container
    st.markdown("""
        <div style="margin: 20px 0; padding: 20px; background: linear-gradient(135deg, rgba(79, 172, 254, 0.08) 0%, rgba(67, 233, 123, 0.08) 100%); 
        border-radius: 12px; border: 2px dashed rgba(79, 172, 254, 0.5);">
    """, unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader(
        "📤 Choose a PDF file to analyze",
        type=['pdf'],
        help="Upload any PDF document for intelligent analysis"
    )
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    if uploaded_file is not None:
        # Initialize session state for PDF analysis
        if 'pdf_analysis' not in st.session_state:
            st.session_state.pdf_analysis = {}
        
        pdf_name = uploaded_file.name
        
        # Extract and process PDF
        if pdf_name not in st.session_state.pdf_analysis:
            with st.spinner("📖 Reading and processing PDF..."):
                pdf_text = extract_pdf_text(uploaded_file)
                
                # Prepare comprehensive analysis
                pdf_data = prepare_pdf_for_analysis(pdf_text)
                
                # Store in session state
                st.session_state.pdf_analysis[pdf_name] = {
                    'full_text': pdf_data['full_text'],
                    'paragraphs': pdf_data['paragraphs'],
                    'sections': pdf_data['sections'],
                    'statistics': pdf_data['statistics'],
                    'excerpt': pdf_data['excerpt'],
                    'processed': True,
                    'summary': None,
                    'keypoints': None,
                    'notes': None,
                }
                st.success("✅ PDF processed successfully!")
        
        # Get current PDF analysis data
        pdf_data = st.session_state.pdf_analysis[pdf_name]
        
        # Tabs for different analyses
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📄 Raw Text", "⭐ Key Insights", "📖 Study Notes", "🎯 Summary", "📥 Download"
        ])
        
        # ===== TAB 1: RAW TEXT =====
        with tab1:
            st.markdown('<div class="result-container">', unsafe_allow_html=True)
            st.subheader("📄 Document Content & Statistics")
            
            # Display statistics with gradient cards
            stats_col1, stats_col2, stats_col3, stats_col4 = st.columns(4)
            with stats_col1:
                st.markdown(f"""
                    <div style="background: linear-gradient(135deg, rgba(102, 126, 234, 0.2) 0%, rgba(118, 75, 162, 0.2) 100%); 
                    padding: 15px; border-radius: 10px; text-align: center; border-left: 3px solid #667eea;">
                        <p style="color: rgba(255, 255, 255, 0.6); margin: 0; font-size: 0.9em;">📝 Words</p>
                        <p style="color: #667eea; font-size: 1.8em; margin: 8px 0 0 0; font-weight: bold;">{pdf_data['statistics']['total_words']:,}</p>
                    </div>
                """, unsafe_allow_html=True)
            with stats_col2:
                st.markdown(f"""
                    <div style="background: linear-gradient(135deg, rgba(240, 147, 251, 0.2) 0%, rgba(245, 87, 108, 0.2) 100%); 
                    padding: 15px; border-radius: 10px; text-align: center; border-left: 3px solid #f093fb;">
                        <p style="color: rgba(255, 255, 255, 0.6); margin: 0; font-size: 0.9em;">📖 Paragraphs</p>
                        <p style="color: #f093fb; font-size: 1.8em; margin: 8px 0 0 0; font-weight: bold;">{pdf_data['statistics']['total_paragraphs']}</p>
                    </div>
                """, unsafe_allow_html=True)
            with stats_col3:
                st.markdown(f"""
                    <div style="background: linear-gradient(135deg, rgba(79, 172, 254, 0.2) 0%, rgba(0, 242, 254, 0.2) 100%); 
                    padding: 15px; border-radius: 10px; text-align: center; border-left: 3px solid #4facfe;">
                        <p style="color: rgba(255, 255, 255, 0.6); margin: 0; font-size: 0.9em;">🔤 Unique Words</p>
                        <p style="color: #4facfe; font-size: 1.8em; margin: 8px 0 0 0; font-weight: bold;">{pdf_data['statistics']['unique_words']:,}</p>
                    </div>
                """, unsafe_allow_html=True)
            with stats_col4:
                minutes = max(1, pdf_data['statistics']['total_words'] // 200)
                st.markdown(f"""
                    <div style="background: linear-gradient(135deg, rgba(67, 233, 123, 0.2) 0%, rgba(56, 249, 215, 0.2) 100%); 
                    padding: 15px; border-radius: 10px; text-align: center; border-left: 3px solid #43e97b;">
                        <p style="color: rgba(255, 255, 255, 0.6); margin: 0; font-size: 0.9em;">⏱️ Read Time</p>
                        <p style="color: #43e97b; font-size: 1.8em; margin: 8px 0 0 0; font-weight: bold;">~{minutes} min</p>
                    </div>
                """, unsafe_allow_html=True)
            
            # Text display options
            col1, col2, col3 = st.columns(3)
            with col1:
                show_full = st.checkbox(
                    "Show Full Text",
                    value=False,
                    key=f"show_full_text_{pdf_name}"
                )
            with col2:
                st.write("")  # Spacing
            with col3:
                st.write("")  # Spacing
            
            if show_full:
                st.markdown("**Full Document Text:**")
                st.text_area(
                    "Complete PDF Content",
                    value=pdf_data['full_text'],
                    height=500,
                    disabled=True,
                    key=f"full_text_area_{pdf_name}"
                )
            else:
                st.markdown("**Document Preview (First 3000 characters):**")
                st.text_area(
                    "PDF Preview",
                    value=pdf_data['full_text'][:3000] + "...\n\n[Click 'Show Full Text' to view the entire document]",
                    height=400,
                    disabled=True,
                    key=f"preview_text_area_{pdf_name}"
                )
            
            # Identified sections
            if pdf_data['sections']:
                st.markdown("---")
                st.subheader("📑 Identified Document Sections")
                for section_name, section_content in pdf_data['sections'].items():
                    with st.expander(f"📌 {section_name.title()}"):
                        st.markdown(f"""
                            <div style="background: linear-gradient(135deg, rgba(102, 126, 234, 0.08) 0%, rgba(240, 147, 251, 0.08) 100%); 
                            padding: 15px; border-radius: 10px; border-left: 3px solid #667eea; line-height: 1.8; color: rgba(255, 255, 255, 0.95);">
                                {section_content[:500]}...
                            </div>
                        """, unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        # ===== TAB 2: KEY INSIGHTS =====
        with tab2:
            st.markdown('<div class="result-container">', unsafe_allow_html=True)
            st.subheader("⭐ Key Insights & Important Points")
            
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown("""
                    <p style="color: rgba(255, 255, 255, 0.8); font-size: 1.05em;">
                    🔍 Extract the most important information specific to this document
                    </p>
                """, unsafe_allow_html=True)
            with col2:
                if st.button("🔄 Regenerate", key=f"regen_keypoints_{pdf_name}"):
                    st.session_state.pdf_analysis[pdf_name]['keypoints'] = None
            
            if st.session_state.pdf_analysis[pdf_name]['keypoints'] is None:
                if st.button("⭐ Extract Key Insights", key=f"extract_keypoints_{pdf_name}"):
                    with st.spinner("🔍 Analyzing PDF content for key insights..."):
                        try:
                            analyzer_results = analyze_pdf_content(
                                pdf_data['full_text'],
                                document_name=uploaded_file.name
                            )
                            keypoints = analyzer_results['keypoints']
                            st.session_state.pdf_analysis[pdf_name]['keypoints'] = keypoints
                            st.success("✅ Key Points Extracted from Document")
                            st.markdown(f"""
                                <div style="background: linear-gradient(135deg, rgba(250, 112, 154, 0.1) 0%, rgba(254, 225, 64, 0.1) 100%); 
                                padding: 20px; border-radius: 12px; border-left: 4px solid #fa709a; line-height: 1.9; color: rgba(255, 255, 255, 0.95); font-size: 1.05em;">
                                    {keypoints.replace(chr(10), '<br>')}
                                </div>
                            """, unsafe_allow_html=True)
                        except Exception as e:
                            st.error(f"❌ Error analyzing PDF: {str(e)}")
            else:
                keypoints = st.session_state.pdf_analysis[pdf_name]['keypoints']
                st.success("✅ Key Points Extracted")
                st.markdown(f"""
                    <div style="background: linear-gradient(135deg, rgba(250, 112, 154, 0.1) 0%, rgba(254, 225, 64, 0.1) 100%); 
                    padding: 20px; border-radius: 12px; border-left: 4px solid #fa709a; line-height: 1.9; color: rgba(255, 255, 255, 0.95); font-size: 1.05em;">
                        {keypoints.replace(chr(10), '<br>')}
                    </div>
                """, unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        # ===== TAB 3: STUDY NOTES =====
        with tab3:
            st.markdown('<div class="result-container">', unsafe_allow_html=True)
            st.subheader("📖 Student-Friendly Study Notes")
            
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown("""
                    <p style="color: rgba(255, 255, 255, 0.8); font-size: 1.05em;">
                    📚 Comprehensive notes for learning and studying based on this document
                    </p>
                """, unsafe_allow_html=True)
            with col2:
                if st.button("🔄 Regenerate", key=f"regen_notes_{pdf_name}"):
                    st.session_state.pdf_analysis[pdf_name]['notes'] = None

            
            if st.session_state.pdf_analysis[pdf_name]['notes'] is None:
                if st.button("📖 Generate Study Notes", key="generate_notes"):
                    with st.spinner("📚 Creating comprehensive study notes from PDF content..."):
                        try:
                            # Get keypoints if available for context
                            keypoints_context = st.session_state.pdf_analysis[pdf_name]['keypoints'] or "Document content analysis"
                            
                            analyzer_results = analyze_pdf_content(
                                pdf_data['full_text'],
                                document_name=uploaded_file.name
                            )
                            notes = analyzer_results['notes']
                            st.session_state.pdf_analysis[pdf_name]['notes'] = notes
                            st.success("✅ Study Notes Generated from Document")
                            st.markdown(f"""
                                <div style="background: linear-gradient(135deg, rgba(240, 147, 251, 0.1) 0%, rgba(100, 200, 255, 0.1) 100%); 
                                padding: 20px; border-radius: 12px; border-left: 4px solid #f093fb; line-height: 1.9; color: rgba(255, 255, 255, 0.95); font-size: 1.05em;">
                                    {notes.replace(chr(10), '<br>')}
                                </div>
                            """, unsafe_allow_html=True)
                        except Exception as e:
                            st.error(f"❌ Error generating notes: {str(e)}")
            else:
                notes = st.session_state.pdf_analysis[pdf_name]['notes']
                st.success("✅ Study Notes Generated")
                st.markdown(f"""
                    <div style="background: linear-gradient(135deg, rgba(240, 147, 251, 0.1) 0%, rgba(100, 200, 255, 0.1) 100%); 
                    padding: 20px; border-radius: 12px; border-left: 4px solid #f093fb; line-height: 1.9; color: rgba(255, 255, 255, 0.95); font-size: 1.05em;">
                        {notes.replace(chr(10), '<br>')}
                    </div>
                """, unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        # ===== TAB 4: SUMMARY =====
        with tab4:
            st.markdown('<div class="result-container">', unsafe_allow_html=True)
            st.subheader("🎯 Comprehensive Document Summary")
            
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown("""
                    <p style="color: rgba(255, 255, 255, 0.8); font-size: 1.05em;">
                    📋 Get a detailed overview based on the actual document content
                    </p>
                """, unsafe_allow_html=True)
            with col2:
                if st.button("🔄 Regenerate", key=f"regen_summary_{pdf_name}"):
                    st.session_state.pdf_analysis[pdf_name]['summary'] = None
            
            if st.session_state.pdf_analysis[pdf_name]['summary'] is None:
                if st.button("🎯 Summarize Document", key="summarize_pdf"):
                    with st.spinner("📄 Generating comprehensive summary from PDF content..."):
                        try:
                            analyzer_results = analyze_pdf_content(
                                pdf_data['full_text'],
                                document_name=uploaded_file.name
                            )
                            summary = analyzer_results['summary']
                            st.session_state.pdf_analysis[pdf_name]['summary'] = summary
                            st.success("✅ Summary Generated from Document")
                            st.markdown(f"""
                                <div style="background: linear-gradient(135deg, rgba(79, 172, 254, 0.1) 0%, rgba(0, 242, 254, 0.1) 100%); 
                                padding: 20px; border-radius: 12px; border-left: 4px solid #4facfe; line-height: 1.9; color: rgba(255, 255, 255, 0.95); font-size: 1.05em;">
                                    {summary.replace(chr(10), '<br>')}
                                </div>
                            """, unsafe_allow_html=True)
                        except Exception as e:
                            st.error(f"❌ Error generating summary: {str(e)}")
            else:
                summary = st.session_state.pdf_analysis[pdf_name]['summary']
                st.success("✅ Summary Generated")
                st.markdown(f"""
                    <div style="background: linear-gradient(135deg, rgba(79, 172, 254, 0.1) 0%, rgba(0, 242, 254, 0.1) 100%); 
                    padding: 20px; border-radius: 12px; border-left: 4px solid #4facfe; line-height: 1.9; color: rgba(255, 255, 255, 0.95); font-size: 1.05em;">
                        {summary.replace(chr(10), '<br>')}
                    </div>
                """, unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        # ===== TAB 5: DOWNLOAD =====
        with tab5:
            st.markdown('<div class="result-container">', unsafe_allow_html=True)
            st.subheader("📥 Download Analysis Results")
            
            # Generate comprehensive report
            full_report = f"""
╔════════════════════════════════════════════════════════════════════╗
║              PDF ANALYSIS REPORT
╚════════════════════════════════════════════════════════════════════╝

📄 Document: {uploaded_file.name}

╔════════════════════════════════════════════════════════════════════╗
║              📊 DOCUMENT STATISTICS
╚════════════════════════════════════════════════════════════════════╝
{format_statistics(pdf_data['statistics'])}

╔════════════════════════════════════════════════════════════════════╗
║              🎯 SUMMARY
╚════════════════════════════════════════════════════════════════════╝
{st.session_state.pdf_analysis[pdf_name]['summary'] if st.session_state.pdf_analysis[pdf_name]['summary'] else 'Not yet generated. Go to Summary tab to generate.'}

╔════════════════════════════════════════════════════════════════════╗
║              ⭐ KEY INSIGHTS
╚════════════════════════════════════════════════════════════════════╝
{st.session_state.pdf_analysis[pdf_name]['keypoints'] if st.session_state.pdf_analysis[pdf_name]['keypoints'] else 'Not yet generated. Go to Key Insights tab to generate.'}

╔════════════════════════════════════════════════════════════════════╗
║              📖 STUDY NOTES
╚════════════════════════════════════════════════════════════════════╝
{st.session_state.pdf_analysis[pdf_name]['notes'] if st.session_state.pdf_analysis[pdf_name]['notes'] else 'Not yet generated. Go to Study Notes tab to generate.'}

╔════════════════════════════════════════════════════════════════════╗
║              📄 FULL DOCUMENT TEXT (FIRST 5000 CHARS)
╚════════════════════════════════════════════════════════════════════╝
{pdf_data['full_text'][:5000]}
... (truncated for display - see full text export for complete content)

Generated by: Autonomous Research Assistant
Date: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
            
            st.markdown("""
                <p style="color: rgba(255, 255, 255, 0.8); font-size: 1.05em; margin-bottom: 20px;">
                📤 Download your complete PDF analysis in multiple formats
                </p>
            """, unsafe_allow_html=True)
            
            # Download full report
            st.download_button(
                label="📋 Download Full Analysis Report (TXT)",
                data=full_report,
                file_name=f"pdf_analysis_{uploaded_file.name.replace('.pdf', '')}.txt",
                mime="text/plain",
                use_container_width=True
            )
            
            # Download summary only
            if st.session_state.pdf_analysis[pdf_name]['summary']:
                st.download_button(
                    label="📝 Download Summary (TXT)",
                    data=st.session_state.pdf_analysis[pdf_name]['summary'],
                    file_name=f"summary_{uploaded_file.name.replace('.pdf', '')}.txt",
                    mime="text/plain",
                    use_container_width=True
                )
            
            st.markdown('</div>', unsafe_allow_html=True)
            
            if show_full:
                st.markdown("**Full Document Text:**")
                st.text_area(
                    "Complete PDF Content",
                    value=pdf_data['full_text'],
                    height=500,
                    disabled=True,
                    key="full_text_area"
                )
            else:
                st.markdown("**Document Preview (First 3000 characters):**")
                st.text_area(
                    "PDF Preview",
                    value=pdf_data['full_text'][:3000] + "...\n\n[Click 'Show Full Text' to view the entire document]",
                    height=400,
                    disabled=True,
                    key="preview_text_area"
                )
            
            # Identified sections
            if pdf_data['sections']:
                st.markdown("---")
                st.subheader("📑 Identified Document Sections")
                for section_name, section_content in pdf_data['sections'].items():
                    with st.expander(f"📌 {section_name.title()}"):
                        st.write(section_content)
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Note: duplicate plain PDF tab block removed to avoid duplicate Streamlit keys
pass  # Footer HTML intentionally hidden (not rendered to users)
