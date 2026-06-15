output "base_url" {
  description = "Base API Gateway endpoint URL"
  value       = aws_api_gateway_stage.api_stage.invoke_url
}