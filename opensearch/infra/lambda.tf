# =========================================================================
# 1. IAM ROLE & POLICIES FOR LAMBDA EXECUTION
# =========================================================================
resource "aws_iam_role" "lambda_execution_role" {
  name = "pdf-processor-execution-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action    = "sts:AssumeRole"
      Effect    = "Allow"
      Principal = { Service = "lambda.amazonaws.com" }
    }]
  })
}

# Attach basic execution rights for CloudWatch Logs and VPC Network Interface creation
resource "aws_iam_role_policy_attachment" "lambda_vpc_basic" {
  role       = aws_iam_role.lambda_execution_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaVPCAccessExecutionRole"
}

# Custom policy allowing the Lambda to read from S3 and process SQS queue messages
resource "aws_iam_policy" "lambda_custom_policy" {
  name        = "pdf-processor-custom-policy"
  description = "Allows data plane operations for S3 and SQS streams"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject"
        ]
        Resource = "${aws_s3_bucket.pdf_storage.arn}/*"
      },
      {
        Effect = "Allow"
        Action = [
          "sqs:ReceiveMessage",
          "sqs:DeleteMessage",
          "sqs:GetQueueAttributes"
        ]
        Resource = aws_sqs_queue.pdf_ingestion_queue.arn
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "lambda_custom_attach" {
  role       = aws_iam_role.lambda_execution_role.name
  policy_arn = aws_iam_policy.lambda_custom_policy.arn
}

# =========================================================================
# 2. CODE PACKAGING (ZIP)
# =========================================================================
# Automatically archives your services/pdf-processor directory on every run
data "archive_file" "lambda_zip" {
  type        = "zip"
  source_dir  = "${path.module}/../services/pdf-processor"
  output_path = "${path.module}/pdf_processor_payload.zip"
}

# =========================================================================
# 3. AWS LAMBDA FUNCTION DEFINITION
# =========================================================================
resource "aws_lambda_function" "pdf_processor" {
  filename         = data.archive_file.lambda_zip.output_path
  source_code_hash = data.archive_file.lambda_zip.output_base64sha256
  
  function_name    = "pdf-ingestion-processor-dev"
  role             = aws_iam_role.lambda_execution_role.arn
  handler          = "handler.lambda_handler" # Points to handler.py -> lambda_handler()
  runtime          = "python3.11"
  
  timeout          = 45  # 45 seconds to accommodate file downloads and parsing
  memory_size      = 512 # Start with 512MB for Phase 1 text parsing

  # Network containment: Mount the compute instances directly into the VPC
  vpc_config {
    subnet_ids         = [aws_subnet.private_a.id, aws_subnet.private_b.id]
    security_group_ids = [aws_security_group.sg_pdf_processor.id]
  }

  # Injects host networking targets down to your application files at runtime
  environment {
    variables = {
      OPENSEARCH_HOST = aws_opensearch_domain.search_cluster.endpoint
    }
  }
}

# =========================================================================
# 4. EVENT BINDING (SQS TRIGGER mapping)
# =========================================================================
# Tells AWS to constantly poll your SQS queue and push records directly to the Lambda
resource "aws_lambda_event_source_mapping" "sqs_trigger" {
  event_source_arn = aws_sqs_queue.pdf_ingestion_queue.arn
  function_name    = aws_lambda_function.pdf_processor.arn
  batch_size       = 1 # Process 1 PDF at a time for simple dev tracking
}

# =========================================================================
# 5. SEARCH API DEPLOYMENT
# =========================================================================

# Package the search-api directory into a zip archive
data "archive_file" "search_api_zip" {
  type        = "zip"
  source_dir  = "${path.module}/../services/search-api"
  output_path = "${path.module}/search_api_payload.zip"
}

# Lambda function resource for search-api Fast API app
resource "aws_lambda_function" "search_api" {
  filename         = data.archive_file.search_api_zip.output_path
  source_code_hash = data.archive_file.search_api_zip.output_base64sha256
  
  function_name    = "search-api-dev"
  role             = aws_iam_role.lambda_execution_role.arn
  handler          = "main.handler" # main.py -> handler (Mangum)
  runtime          = "python3.11"
  
  timeout          = 30
  memory_size      = 512

  # Restricts the search execution context inside the private VPC boundaries
  vpc_config {
    subnet_ids         = [aws_subnet.private_a.id, aws_subnet.private_b.id]
    security_group_ids = [aws_security_group.sg_search_api.id]
  }

  # Injects the internal cluster endpoint variable down into the backend script
  environment {
    variables = {
      OPENSEARCH_HOST = aws_opensearch_domain.search_cluster.endpoint
    }
  }
}

# Create a public Function URL endpoint for testing/accessing search-api
resource "aws_lambda_function_url" "search_api_url" {
  function_name      = aws_lambda_function.search_api.function_name
  authorization_type = "NONE"
}

output "search_api_endpoint" {
  description = "The public endpoint URL of the FastAPI Search API Lambda"
  value       = aws_lambda_function_url.search_api_url.function_url
}