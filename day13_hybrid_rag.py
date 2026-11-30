
import os
import re
import hashlib

from pathlib import Path
from typing import List

from dotenv import load_dotenv
from pydantic import BaseModel, Field

from rank_bm25 import BM25Okapi

from langchain_core.documents import Document
from langchain_core.messages import HumanMessage, SystemMessage

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter


# ==========================================
# 1. CONFIGURATION
# ==========================================

load_dotenv()

if not os.getenv("OPENAI_API_KEY"):
    raise ValueError("OPENAI_API_KEY is missing in .env")

BASE_DIR = Path(__file__).parent

KNOWLEDGE_DIR = BASE_DIR / "knowledge_base"
CHROMA_DIR = BASE_DIR / "chroma_db"

COLLECTION_NAME = "day13_hybrid_rag"

TOP_K = 5

llm = ChatOpenAI(
    model="gpt-5.5",
    temperature=0
)

embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small"
)


# ==========================================
# 2. LOAD AND SPLIT DOCUMENTS
# ==========================================

def load_documents():

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100
    )

    documents = []

    for file_path in KNOWLEDGE_DIR.glob("*.txt"):

        category = file_path.stem

        text = file_path.read_text(
            encoding="utf-8"
        )

        chunks = splitter.split_text(text)

        for index, chunk in enumerate(chunks):

            unique_text = (
                f"{file_path.name}|{index}|{chunk}"
            )

            doc_id = hashlib.sha256(
                unique_text.encode("utf-8")
            ).hexdigest()

            documents.append(
                Document(
                    page_content=chunk,
                    metadata={
                        "source": file_path.name,
                        "category": category,
                        "doc_id": doc_id
                    }
                )
            )

    if not documents:
        raise ValueError(
            "No TXT documents found in knowledge_base."
        )

    print(f"Loaded {len(documents)} chunks.")

    return documents


documents = load_documents()


# ==========================================
# 3. INITIALIZE CHROMA VECTOR DATABASE
# ==========================================

vector_store = Chroma(
    collection_name=COLLECTION_NAME,
    embedding_function=embeddings,
    persist_directory=str(CHROMA_DIR)
)

if vector_store._collection.count() == 0:

    print("Creating vector index...")

    vector_store.add_documents(
        documents,
        ids=[
            doc.metadata["doc_id"]
            for doc in documents
        ]
    )

    print("Vector index created.")

else:

    print(
        "Existing Chroma index loaded:",
        vector_store._collection.count()
    )


# ==========================================
# 4. CREATE BM25 KEYWORD SEARCH
# ==========================================

def tokenize(text: str):

    return re.findall(
        r"[a-zA-Z0-9_]+",
        text.lower()
    )


bm25_corpus = [
    tokenize(doc.page_content)
    for doc in documents
]

bm25 = BM25Okapi(bm25_corpus)


def keyword_search(
    query: str,
    category: str = "all",
    k: int = 5
):

    query_tokens = tokenize(query)

    scores = bm25.get_scores(query_tokens)

    ranked_indices = sorted(
        range(len(scores)),
        key=lambda index: scores[index],
        reverse=True
    )

    results = []

    for index in ranked_indices:

        doc = documents[index]

        if (
            category != "all"
            and doc.metadata["category"] != category
        ):
            continue

        results.append(doc)

        if len(results) == k:
            break

    return results


# ==========================================
# 5. VECTOR SEARCH
# ==========================================

def vector_search(
    query: str,
    category: str = "all",
    k: int = 5
):

    search_filter = None

    if category != "all":

        search_filter = {
            "category": category
        }

    return vector_store.similarity_search(
        query,
        k=k,
        filter=search_filter
    )


# ==========================================
# 6. HYBRID SEARCH USING RRF
# ==========================================

def hybrid_search(
    query: str,
    category: str = "all",
    k: int = 5
):

    vector_results = vector_search(
        query,
        category,
        k
    )

    keyword_results = keyword_search(
        query,
        category,
        k
    )

    # Reciprocal Rank Fusion
    rrf_scores = {}

    doc_lookup = {}

    rrf_constant = 60

    for results in [
        vector_results,
        keyword_results
    ]:

        for rank, doc in enumerate(results, start=1):

            doc_id = doc.metadata["doc_id"]

            doc_lookup[doc_id] = doc

            rrf_scores[doc_id] = (
                rrf_scores.get(doc_id, 0)
                + 1 / (rrf_constant + rank)
            )

    ranked_ids = sorted(
        rrf_scores,
        key=rrf_scores.get,
        reverse=True
    )

    hybrid_results = [
        doc_lookup[doc_id]
        for doc_id in ranked_ids[:k]
    ]

    print("\n===== HYBRID SEARCH =====")

    for index, doc in enumerate(
        hybrid_results,
        start=1
    ):

        print(
            f"\nRank {index}: "
            f"{doc.metadata['source']}"
        )

        print(doc.page_content[:200])

    return hybrid_results


# ==========================================
# 7. RERANKING OUTPUT SCHEMA
# ==========================================

class RankedDocument(BaseModel):

    index: int = Field(
        description="Original document index, starting from zero"
    )

    score: float = Field(
        ge=0,
        le=10,
        description="Relevance score between 0 and 10"
    )


class RerankOutput(BaseModel):

    rankings: List[RankedDocument]


# ==========================================
# 8. LLM RERANKING
# ==========================================

def rerank_documents(
    query: str,
    docs: list[Document]
):

    if not docs:
        return []

    candidates = "\n\n".join(
        [
            f"Document index: {index}\n"
            f"Content: {doc.page_content}"
            for index, doc in enumerate(docs)
        ]
    )

    reranker = llm.with_structured_output(
        RerankOutput
    )

    prompt = f"""
You are a document relevance evaluator.

User question:
{query}

Candidate documents:
{candidates}

Evaluate each document against the user question.

Return one ranking for every candidate document.

Use a relevance score between 0 and 10.

10 means highly relevant.
0 means completely irrelevant.

Do not invent document information.
Use the original document indexes.
"""

    result = reranker.invoke(prompt)

    valid_rankings = {}

    for item in result.rankings:

        if 0 <= item.index < len(docs):

            valid_rankings[item.index] = item.score

    # Missing scores are treated as zero.
    ranked_indices = sorted(
        range(len(docs)),
        key=lambda index: valid_rankings.get(index, 0),
        reverse=True
    )

    reranked_docs = [
        docs[index]
        for index in ranked_indices
    ]

    print("\n===== RERANKING RESULTS =====")

    for index in ranked_indices:

        print(
            f"Document {index}: "
            f"Score = {valid_rankings.get(index, 0)}"
        )

    return reranked_docs


# ==========================================
# 9. CONTEXTUAL COMPRESSION
# ==========================================

def compress_context(
    query: str,
    docs: list[Document]
):

    if not docs:
        return ""

    context = "\n\n".join(
        doc.page_content
        for doc in docs
    )

    prompt = f"""
You are a context compression assistant.

User question:
{query}

Retrieved documents:
{context}

Extract only information that directly helps
answer the user question.

Preserve important technical terms, facts,
conditions and distinctions.

Do not add new information.

If no useful information exists, return:
NO RELEVANT CONTEXT
"""

    response = llm.invoke(prompt)

    return response.content


# ==========================================
# 10. GENERATE FINAL ANSWER
# ==========================================

def generate_answer(
    query: str,
    compressed_context: str
):

    if (
        not compressed_context
        or "NO RELEVANT CONTEXT" in compressed_context.upper()
    ):

        return (
            "I could not find relevant information "
            "in the knowledge base."
        )

    prompt = f"""
You are a Senior Data Engineering AI Assistant.

Answer the question using only the context provided.

If the context is insufficient, clearly mention
what information is missing.

Question:
{query}

Context:
{compressed_context}

Provide a clear technical explanation with examples
where appropriate.
"""

    response = llm.invoke(prompt)

    return response.content


# ==========================================
# 11. COMPLETE ADVANCED RAG PIPELINE
# ==========================================

def ask_rag_agent(
    question: str,
    category: str = "all"
):

    print("\n" + "=" * 70)

    print("USER QUESTION:")
    print(question)

    # Step 1: Hybrid retrieval
    hybrid_docs = hybrid_search(
        question,
        category=category,
        k=TOP_K
    )

    # Step 2: Reranking
    reranked_docs = rerank_documents(
        question,
        hybrid_docs
    )

    # Keep top three documents
    top_docs = reranked_docs[:3]

    # Step 3: Contextual compression
    compressed_context = compress_context(
        question,
        top_docs
    )

    print("\n===== COMPRESSED CONTEXT =====")
    print(compressed_context)

    # Step 4: Answer generation
    answer = generate_answer(
        question,
        compressed_context
    )

    print("\n===== FINAL ANSWER =====")
    print(answer)

    print("\n===== SOURCES =====")

    for doc in top_docs:

        print(
            doc.metadata["source"]
        )

    return answer


# ==========================================
# 12. MAIN EXECUTION
# ==========================================

if __name__ == "__main__":

    test_questions = [

        (
            "What is Unity Catalog and what are its features?",
            "databricks"
        ),

        (
            "Explain watermark-based incremental loading.",
            "azure_data_factory"
        ),

        (
            "How can I improve Spark performance?",
            "databricks"
        ),

        (
            "What is Delta Lake and how does MERGE work?",
            "databricks"
        )
    ]

    for question, category in test_questions:

        ask_rag_agent(
            question,
            category
        )
