from langchain_community.llms import Ollama
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores import Chroma
from app.core.config import settings

class RAGService:
    def __init__(self):
        self.embeddings = OllamaEmbeddings(
            base_url=settings.OLLAMA_BASE_URL,
            model=settings.OLLAMA_MODEL
        )
        self.llm = Ollama(
            base_url=settings.OLLAMA_BASE_URL,
            model=settings.OLLAMA_MODEL
        )
        self.vector_store = Chroma(
            collection_name="simplifx_docs",
            embedding_function=self.embeddings,
            persist_directory="./chroma_data"
        )
    
    def add_document(self, text: str, metadata: dict = None):
        self.vector_store.add_texts(texts=[text], metadatas=[metadata] if metadata else None)
        self.vector_store.persist()
    
    def query(self, question: str) -> str:
        docs = self.vector_store.similarity_search(question, k=3)
        context = "\n".join([doc.page_content for doc in docs])
        prompt = f"Use the following context to answer the question.\n\nContext:\n{context}\n\nQuestion:\n{question}\n\nAnswer:"
        return self.llm.invoke(prompt)

rag_service = RAGService()
