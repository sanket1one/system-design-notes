import os
from opensearchpy import OpenSearch, helpers

def bulk_index_to_opensearch(chunks):
    # Connect to Opensearch
    opensearch_host = os.environ.get("OPENSEARCH_HOST")
    client = OpenSearch(
        hosts = [{'host': opensearch_host, 'port': 443}],
        use_ssl = True,
        verify_certs=False,
        ssl_show_warn=False
    )

    # Create Index if not exist
    index_name = "note-chunks-dev"
    actions = [
        {
            "_index": index_name,
            "_source": {
                "file_name": chunk["file_name"],
                "page_number": chunk["page_num"],
                "content": chunk["content"]
            }
        }
        for chunk in chunks
    ]
    
    # Execute high-performance bulk stream
    success, errors = helpers.bulk(client, actions, chunk_size = 500, request_timeout = 20)

    if errors:
        print("Errors during indexing:", errors)
    else:
        print(f"Successfully indexed {success} documents")

    