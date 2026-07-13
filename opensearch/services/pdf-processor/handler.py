import json
from parser import extract_text_from_s3
from indexer import bulk_index_to_opensearch
import urllib.parse

def lambda_handler(event, context):
    # Loop over incoming queue batch items
    for sqs_record in event["Records"]:
        # SQS wraps the original notification inside a stringified 'body'
        s3_notification = json.loads(sqs_record['body'])

        for s3_record in s3_notification.get("Records", []):
            bucket = s3_record['s3']['bucket']['name']
            raw_obj_key = s3_record['s3']['object']['key']
            object_key = urllib.parse.unquote_plus(raw_obj_key)

            
            print(f"Orchestrating Ingestion for S3 Target: {bucket}/{object_key}")

            chunks = extract_text_from_s3(bucket, object_key)
            print(f"Extracted {len(chunks) if chunks else 0} chunks from PDF")
            
            bulk_index_to_opensearch(chunks)
            print("Successfully indexed chunks to OpenSearch")

    return {
        "statusCode": 200,
        "body": json.dumps("Injection stream completed successfully")
    }