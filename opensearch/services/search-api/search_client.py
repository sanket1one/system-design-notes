import os
from opensearchpy import OpenSearch

def execute_lexical_search(query_string: str):
    opensearch_host = os.environ.get('OPENSEARCH_HOST', 'localhost')

    client = OpenSearch(
        hosts=[{'host': opensearch_host, 'port': 443}],
        use_ssl=True,
        verify_certs=False,
        ssl_show_warn=False
    )

    index_name = "note-chunks-dev"

    # Phase 1: Standard BM25 keyword Matching Query DSL
    search_body = {
        "size": 5, # return 5 relevant pagess
        "query": {
            "match": {
                "content": {
                    "query": query_string
                }
            }
        }
    }
    
    response = client.search(index=index_name, body=search_body)

    # format raw elastic search '_source' structures into clean outputs
    results = []
    for hit in response["hits"]["hits"]:
        source = hit['_source']
        results.append({
            "score": hit['_score'],
            'file_name': source.get('file_name'),
            'page_number': source.get('page_number'),
            "content": source.get("content")[:200] + "..."
        })
    return results