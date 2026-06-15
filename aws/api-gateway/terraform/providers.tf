terraform {
    required_version = ">= 1.0.0"
    required_providers {
        aws = {
            source = "hashicorp/aws"
            version = ">= 5.44.0"
        }
    }
}

provider "aws" {
    region = "us-east-1"
    access_key = "mock"
    secret_key = "mock"
    skip_credentials_validation = true
    skip_metadata_api_check = true
    skip_requesting_account_id = true

    # Redirect APIs to LocalStack
    endpoints {
        apigateway = "http://localhost:4566"
        apigatewayv2 = "http://localhost:4566"
        lambda = "http://localhost:4566"
        iam = "http://localhost:4566"
    }
}

