# =========================================================================
# 1. AWS IAM SERVICE-LINKED ROLE FOR OPENSEARCH
# =========================================================================
# OpenSearch requires a service-linked role to configure network interfaces 
# inside your custom VPC subnets.
resource "aws_iam_service_linked_role" "opensearch" {
  aws_service_name = "opensearchservice.amazonaws.com"
  description      = "Managed service role for OpenSearch cluster deployment"
  
  # Prevents recreation errors if the role already exists in your AWS account
  lifecycle {
    ignore_changes = [aws_service_name]
  }
}

# =========================================================================
# 2. AMAZON OPENSEARCH SERVICE DOMAIN DEFINITION
# =========================================================================
resource "aws_opensearch_domain" "search_cluster" {
  domain_name    = "notes-chunks-dev-cluster"
  engine_version = "OpenSearch_2.11" # Stable production-ready baseline

  # Compute/Storage Sizing (Kept low for cost-effective development)
  cluster_config {
    instance_type          = "t3.small.search" # Dev-tier burstable instance
    instance_count         = 1                  # Single node for development phase
    dedicated_master_enabled = false
    zone_awareness_enabled   = false            # Set to true for Multi-AZ production
  }

  ebs_options {
    ebs_enabled = true
    volume_size = 10 # 10 GB of general-purpose SSD storage
    volume_type = "gp3"
  }

  # =========================================================================
  # 3. ISOLATED NETWORKING CONFIGURATION (VPC)
  # =========================================================================
  vpc_options {
    # Places the search node strictly inside your private subnet boundary
    subnet_ids = [aws_subnet.private_a.id]
    
    # Attaches the firewall group that only permits traffic from your backend apps
    security_group_ids = [aws_security_group.sg_opensearch.id]
  }

  # Security configurations for standard data compliance
  encrypt_at_rest {
    enabled = true
  }

  node_to_node_encryption {
    enabled = true
  }

  domain_endpoint_options {
    enforce_https       = true
    tls_security_policy = "Policy-Min-TLS-1-2-2019-07"
  }

  # =========================================================================
  # 4. DOMAIN ACCESS CONTROL POLICY
  # =========================================================================
  # This IAM policy grants internal network components access to perform HTTP
  # operations against the OpenSearch endpoints.
  access_policies = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect    = "Allow"
        Principal = { AWS = "*" }
        Action    = "es:*"
        Resource  = "arn:aws:es:${data.aws_region.current.region}:${data.aws_caller_identity.current.account_id}:domain/notes-chunks-dev-cluster/*"
      }
    ]
  })

  depends_on = [aws_iam_service_linked_role.opensearch]

  tags = {
    Name        = "notes-chunks-dev-cluster"
    Environment = "development"
  }
}

# =========================================================================
# 5. DATA HELPERS & EXPORTS
# =========================================================================
data "aws_region" "current" {}
data "aws_caller_identity" "current" {}

output "opensearch_endpoint" {
  description = "The private VPC endpoint used by your FastAPI and Lambda apps"
  value       = aws_opensearch_domain.search_cluster.endpoint
}