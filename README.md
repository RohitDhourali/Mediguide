#  MediGuide

**An AI-powered Retrieval-Augmented Generation (RAG) system for intelligent drug information retrieval using the Nepalese National Formulary.**

##  About

MediGuide is a domain-specific medical RAG system that enables users to retrieve accurate drug information through natural language queries. It leverages semantic search and large language models to provide citation-based answers from the Nepalese National Formulary.

##  Features

* Semantic search over medical documents
* Drug dosage and indication retrieval
* Contraindications and adverse effects
* Drug interaction lookup
* Pregnancy and lactation safety information
* Citation-based responses

##  Tech Stack

* Python
* PyMuPDF
* BAAI BGE-M3
* Qdrant
* Large Language Model (LLM)

##  Future Work

* Hybrid retrieval
* Medical knowledge graph
* Web interface
* API integration
* Multilingual support

##  Disclaimer

This project is for educational and research purposes only and should not replace professional medical advice.
# Getting Started

Follow the steps below to set up and run MediGuide on your local machine.

## Prerequisites

Before you begin, make sure you have the following installed:

* Python 3.11 or later
* Git
* A Qdrant instance (local Docker or Qdrant Cloud)
* A OPENROUTER API KEY (for Llm inference)

## 1. Clone the Repository

## 2. Create a Virtual Environment

### Windows

```bash
python -m venv .venv
.venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## 4. Configure Environment

Open `src/config.py` and update the required configuration values.

Example:

```python
GROQ_API_KEY = "your_api_key"
QDRANT_URL = "http://localhost:6333"
```

If you are using Qdrant Cloud, replace the URL and API key with your own credentials.

## Dataset

The National Formulary dataset is already included in the repository under:

```text
dataset/
└── data.pdf

## 6. Extract and Process the Data

Run the preprocessing pipeline in the following order:

### Extract text

```bash
python src/text_extractor.py
```

### Create structured drug records

```bash
python src/chunker.py
```

### Generate embeddings and build the vector database

```bash
python src/embedding/ingest.py
```

This step will:

* Generate embeddings for every drug record
* Create the Qdrant collection (if it does not already exist)
* Upload all vectors to the database

## 7. Run the Application

Start the interactive chatbot:

```bash
python src/rag.py
```

You can now ask medication-related questions, for example:

```
What is the dosage of amoxicillin?

What are the contraindications of aluminium hydroxide?

Can a 2-year-old take cetirizine?

What are the side effects of ibuprofen?
```

## Project Structure

```
dataset/
    data.pdf

output/
    extracted.txt
    cleaned.txt
    drug_records.json
    drug_embeddings.json

src/
    text_extractor.py
    chunker.py
    rag.py
    search.py
    config.py

    embedding/
        embedder.py
        ingest.py

    llm/
        llama.py
```

## Notes

* The embedding pipeline only needs to be executed once unless the dataset changes.
* If you update the PDF or preprocessing logic, delete the existing Qdrant collection and run the ingestion pipeline again.
* Ensure your API keys and credentials are **never committed** to Git. Store sensitive information using environment variables or a local configuration file.

