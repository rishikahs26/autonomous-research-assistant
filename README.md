# Autonomous Research Assistant

An autonomous AI-powered research assistant that searches academic papers, summarizes findings, identifies research gaps, and generates presentation slides.

## Features

- **Researcher Agent**: Searches arXiv and Semantic Scholar for relevant papers
- **Summarizer Agent**: Generates concise summaries and extracts key findings
- **Gap Agent**: Identifies research gaps, limitations, and future work directions
- **Presentation Agent**: Creates presentation slides from research insights

## Project Structure

```
autonomous-research-assistant/
├── app.py                          # Main entry point
├── requirements.txt                # Python dependencies
├── .env                            # Environment variables
├── config/
│   └── settings.py                 # Configuration settings
├── agents/
│   ├── researcher_agent.py         # Paper search and retrieval
│   ├── summarizer_agent.py         # Paper summarization
│   ├── gap_agent.py                # Gap analysis
│   └── presentation_agent.py       # Slide generation
├── tools/
│   ├── arxiv_tool.py               # arXiv API client
│   ├── semantic_scholar_tool.py    # Semantic Scholar API client
│   ├── pdf_reader.py               # PDF text extraction
│   └── vector_store.py             # Vector embedding storage
├── memory/
│   └── faiss_memory.py             # FAISS-based memory system
└── utils/
    └── helpers.py                  # Utility functions
```

## Installation

1. Clone the repository
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

## Usage

Run the research assistant:
```bash
python app.py
```

Enter your research query when prompted, and the assistant will:
1. Search for relevant papers
2. Generate summaries
3. Analyze research gaps
4. Create a presentation with findings

## Configuration

Edit `.env` to configure:
- LLM settings (model, temperature, max tokens)
- API keys (OpenAI, Anthropic)
- Vector store settings
- Research tool parameters

## Dependencies

- **LLMs**: OpenAI, Anthropic
- **Paper APIs**: arXiv, Semantic Scholar
- **Embeddings**: sentence-transformers
- **Vector Store**: FAISS
- **PDF Processing**: pdfplumber
- **Framework**: LangChain

See `requirements.txt` for complete list.

## Development

Each agent is designed to be modular and extensible. Implement the TODOs in each agent file to add specific functionality.

## License

MIT

## Contributing

Contributions are welcome! Please ensure code follows project structure and conventions.

