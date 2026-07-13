import boto3
from pypdf import PdfReader
import io


def extract_text_from_s3(bucket_name, file_key):
    chunks = []
    try:
        # Fetch Object from S3
        s3_client = boto3.client('s3')
        print(f"Downloading from S3: {bucket_name}/{file_key}")
        s3_response = s3_client.get_object(Bucket=bucket_name, Key=file_key)
        print("S3 download completed. Parsing PDF...")
        
        # Create seekable BytesIO stream in memory
        s3_stream = io.BytesIO(s3_response["Body"].read())
            
        # Parse PDF
        reader = PdfReader(s3_stream)

        # Extract text page by page
        for page_num, page in enumerate(reader.pages):
            text = page.extract_text().strip()
            if text:
                chunks.append({
                    "file_name": file_key,
                    "page_num": page_num + 1,
                    "content": text.strip()
                })
    except boto3.exceptions.botocore.exceptions.ClientError as e:
        print(f"AWS s3 Error: {e.response['Error']['Message']}")
    except Exception as e:
        print(f"An unexpected error occurred during processing: {e}")
    
    return chunks
    
        