# ==========================================
# 1. LAMBDA FUNCTION CONFIGURATION
# ==========================================


# create a zip archive of your source code on the fly

data "archive_file" "lambda_zip" {
    type = "zip"
    source_dir = "${path.module}/../src"
    output_path = "${path.module}/lambda.zip"
}

# Mock IAM role for Lambda (Required By AWS, mocked by localstack)
resource "aws_iam_role" "lambda_role" {
    name = "health_lambda_role"

    assume_role_policy = jsonencode({
        "Version": "2012-10-17"
        "Statement": [
            {
                "Effect": "Allow",
                "Principal": {
                    "Service": "lambda.amazonaws.com"
                },
                "Action": "sts:AssumeRole"
            }
        ]
    })
}

# The lambda function resource
resource "aws_lambda_function" "health_lambda" {
    filename = data.archive_file.lambda_zip.output_path
    function_name = "health-check-handler"
    role = aws_iam_role.lambda_role.arn
    handler = "handlers.health.handler" # Points to the src/handles/health.py -> def handler
    source_code_hash = data.archive_file.lambda_zip.output_base64sha256
    runtime = "python3.12"
}

# ==========================================
# 2. API GATEWAY V1 (REST API) CONFIGURATION
# ==========================================


# Create the REST API Gateway container
resource "aws_api_gateway_rest_api" "rest_api" {
    name = "task-tracker-api"
}

# Create /health resource
resource "aws_api_gateway_resource" "health_resource" {
    rest_api_id = aws_api_gateway_rest_api.rest_api.id
    parent_id   = aws_api_gateway_rest_api.rest_api.root_resource_id
    path_part   = "health"
}

# Create GET method on /health resource
resource "aws_api_gateway_method" "health_method" {
    rest_api_id   = aws_api_gateway_rest_api.rest_api.id
    resource_id   = aws_api_gateway_resource.health_resource.id
    http_method   = "GET"
    authorization = "NONE"
}

# Integrate the method with the lambda function
resource "aws_api_gateway_integration" "lambda_integration" {
    rest_api_id             = aws_api_gateway_rest_api.rest_api.id
    resource_id             = aws_api_gateway_resource.health_resource.id
    http_method             = aws_api_gateway_method.health_method.http_method
    integration_http_method = "POST" # Lambda functions always use POST for invocation
    type                    = "AWS_PROXY"
    uri                     = aws_lambda_function.health_lambda.invoke_arn
}

# Deploy the API Gateway REST API
resource "aws_api_gateway_deployment" "api_deployment" {
    rest_api_id = aws_api_gateway_rest_api.rest_api.id

    depends_on = [
        aws_api_gateway_integration.lambda_integration
    ]
}

# Create a deployment stage (e.g., dev)
resource "aws_api_gateway_stage" "api_stage" {
    rest_api_id   = aws_api_gateway_rest_api.rest_api.id
    deployment_id = aws_api_gateway_deployment.api_deployment.id
    stage_name    = "dev"
}

# Give permission to API Gateway to invoke lambda function
resource "aws_lambda_permission" "api_gw_permission" {
    statement_id  = "AllowExecutionFromApiGateway"
    action        = "lambda:InvokeFunction"
    function_name = aws_lambda_function.health_lambda.function_name
    principal     = "apigateway.amazonaws.com"

    source_arn = "${aws_api_gateway_rest_api.rest_api.execution_arn}/*/*"
}