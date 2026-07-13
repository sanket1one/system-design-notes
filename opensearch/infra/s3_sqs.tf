# =========================================================================
# 1. STORAGE LAYER (AMAZON S3)
# =========================================================================
resource "aws_s3_bucket" "pdf_storage" {
  bucket        = "notes-dev-raw-pdf-storage" # Must be globally unique
  force_destroy = true                       # Allows terraform destroy to empty the bucket completely

  tags = {
    Name        = "notes-dev-raw-pdf-storage"
    Environment = "development"
  }
}

# Block all public access to the bucket to maintain zero-trust security
resource "aws_s3_bucket_public_access_block" "pdf_storage_privacy" {
  bucket = aws_s3_bucket.pdf_storage.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# =========================================================================
# 2. MESSAGING LAYER (AMAZON SQS)
# =========================================================================
resource "aws_sqs_queue" "pdf_ingestion_queue" {
  name       = "pdf-ingestion-dev-queue"
  
  # AWS Lambda best practice: The queue visibility timeout must be equal to 
  # or greater than the timeout of the consuming Lambda function. 
  # We set it to 60 seconds assuming a 30-60 second Lambda timeout boundary.
  visibility_timeout_seconds = 60
  
  # Retain messages for up to 1 day in the queue for dev debugging
  message_retention_seconds = 86400

  tags = {
    Name        = "pdf-ingestion-dev-queue"
    Environment = "development"
  }
}

# =========================================================================
# 3. ACCESS CONTROLS (IAM QUEUE POLICY)
# =========================================================================
# This policy permits your specific S3 bucket to publish object-created events 
# straight into the SQS queue stream.
resource "aws_sqs_queue_policy" "s3_to_sqs_policy" {
  queue_url = aws_sqs_queue.pdf_ingestion_queue.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect    = "Allow"
        Principal = { Service = "s3.amazonaws.com" }
        Action    = "sqs:SendMessage"
        Resource  = aws_sqs_queue.pdf_ingestion_queue.arn
        Condition = {
          ArnEquals = {
            "aws:SourceArn" = aws_s3_bucket.pdf_storage.arn
          }
        }
      }
    ]
  })
}

# =========================================================================
# 4. EVENT BINDING (S3 BUCKET NOTIFICATION)
# =========================================================================
# Connects the pieces together: Whenever any file ending with ".pdf" is placed
# inside the bucket, S3 drops a notification payload directly into the SQS queue.
resource "aws_s3_bucket_notification" "bucket_notification" {
  bucket = aws_s3_bucket.pdf_storage.id

  queue {
    queue_arn     = aws_sqs_queue.pdf_ingestion_queue.arn
    events        = ["s3:ObjectCreated:*"]
    filter_suffix = ".pdf"
  }

  # Ensures the SQS policy is firmly established before S3 tries to test the connection path
  depends_on = [aws_sqs_queue_policy.s3_to_sqs_policy]
}

# =========================================================================
# 5. DATA EXPORTS
# =========================================================================
output "s3_bucket_name" {
  value = aws_s3_bucket.pdf_storage.id
}

output "sqs_queue_arn" {
  value = aws_sqs_queue.pdf_ingestion_queue.arn
}

output "sqs_queue_url" {
  value = aws_sqs_queue.pdf_ingestion_queue.id
}