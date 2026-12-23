# LexGuard AI.1

Agentic RAG system for Egyptian employment contract auditing, 
legal question answering, risk detection, and selective contract redlining.

## 1. Requirements

- Python 3.10.11 (tested version)
- Git
- Groq API Key
- Internet connection for model downloads and API requests
- Python dependencies listed in requirements.txt

## 2. For Existing Team Members

If the project is already cloned, run:

```powershell
git switch feature/rag-and-routing
git pull origin feature/rag-and-routing
```

Activate the existing virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install missing dependencies if needed:

```powershell
python -m pip install -r requirements.txt
```

Run the application:

```powershell
python -m streamlit run app.py
```

Open http://localhost:8501 in your browser.

If your environment and local vector database are already
configured, there is no need to rebuild them.

## 3. Fresh Installation

```powershell
git clone https://github.com/omarahmed2205/lexguard-agentic-rag.git
cd lexguard-agentic-rag
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Use Python 3.10 for compatibility with the tested environment.

## 4. API Key Configuration

Create a file named .env in the project root.

Add your own Groq API key:

```env
GROQ_API_KEY=YOUR_API_KEY_HERE
```

Verify configuration without printing the secret:

```powershell
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print(bool(os.getenv('GROQ_API_KEY')))"
```

Expected output: True.

Never upload the .env file or real API keys to GitHub.

## 5. Vector Database Setup

Required only if the local vector database is missing
or the knowledge base has changed.

Stop any running Streamlit instances before indexing.

```powershell
python -m src.ingestion.vector_store
```

Configuration:

- Database: Local Qdrant
- Collection: lexguard_labor_law
- Embedding model: BAAI/bge-m3
- Database directory: data/vector_db/
- Chunk size: 1200 characters
- Chunk overlap: 150 characters

The initial embedding model download may take several minutes
and require significant disk space.

Warning: Running the indexing command rebuilds the project's
existing Qdrant collection.

## 6. Technologies

- Python
- LangChain
- LangGraph
- Groq API
- Qdrant
- Hugging Face Embeddings
- Streamlit
- Pydantic
- PyPDF
- Python-DOCX
- Pandas
- NumPy
- Scikit-learn
- Plotly

All Python dependencies are available in requirements.txt.

## 7. Application Features

- Contract upload and text input
- Legal question answering
- Intent routing
- Clause extraction
- Legal evidence retrieval
- Risk analysis
- Evaluator
- Query rewriting
- Maximum of three self-correction retries
- Human-in-the-Loop checkpointing
- Individual clause approval
- Selective contract redlining
- Contract download
- Basic execution trace

## 8. Testing

Run the following regression tests from the project root:

```powershell
python test_clause_extractor.py
python test_risk_analyzer.py
python test_self_correction.py
python test_human_review.py
python test_redliner.py
python test_conversation_nodes.py
python test_workflow.py
python test_partial_approval.py
```

Live integration tests:

```powershell
python test_live_audit.py
python test_evaluator.py
python test_end_to_end.py
```

Live tests require a valid API key and an initialized database.

## 9. Current Development Status

Member 1:
- Knowledge base, ingestion, retrieval and intent routing.

Member 2:
- Contract audit pipeline.
- Evaluation and self-correction.
- Human review and redlining.
- LangGraph workflow.

Member 3 (partially completed):
- Streamlit dashboard and backend integration.
- Individual clause approval implementation.
- Basic execution trace.

Remaining:
- Live UI testing of individual clause approval and rejection.
- Execution visualization improvements.
- Full-system quantitative benchmarking.
- Final integration testing.
- Final documentation and report.

## 10. Known Limitations

- Legal conclusions require professional verification.
- Clean contract baseline results may require further review.
- Contract text is processed using an external AI API.
- Use synthetic or anonymized contract data.
- PDF and DOCX uploads are processed as text; original document
  formatting is not preserved.
- Workflow checkpoints are stored in memory.

## 11. Repository

https://github.com/omarahmed2205/lexguard-agentic-rag

Default branch: feature/rag-and-routing

## Member 3 Evaluation

Run the benchmark:

python benchmark.py

Final regression testing: 36/36 checks passed.

Benchmark results and final technical documentation
are available in the evaluation directory.
