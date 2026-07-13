from fastapi import FastAPI, Query
from dotenv import load_dotenv
from mangum import Mangum

# Load local environment variables from .env file
load_dotenv()

# pyrefly: ignore [missing-import]
from search_client import execute_lexical_search


app = FastAPI(title="Note Search Engine- Phase 1")
handler = Mangum(app)

@app.get("/search")
def search_notes(query: str = Query(..., escription="The keyword or phrase to search for inside notes")):
    if not query.strip():
        return {"results": []}
    
    try:
        search_result = execute_lexical_search(query)
        return {"query": query, "results": search_result}
    except Exception as e:
        return {"query": query, "error": str(e), "status": "failed"}
    