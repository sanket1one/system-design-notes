# ==========================================
# 1. PROVIDER & WEATHERPROOF NETWORK CORE
# ==========================================

terraform {
  required_version = ">= 1.0.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 5.0"
    }
  }
}

provider "aws" {
  region = "us-east-1"
}

resource "aws_vpc" "search_vpc" {
  cidr_block = "10.0.0.0/16"

  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = {
    Name        = "search-app-vpc-dev"
    Environment = "development"
  }
}

# ==========================================
# 2. INTERNET GATEWAY & SUBNET TOPOLOGY
# ==========================================

resource "aws_internet_gateway" "igw" {
  vpc_id = aws_vpc.search_vpc.id

  tags = {
    Name = "search-app-igw"
  }
}

# Public Subnet (For Load Balancer/ API exposure)
resource "aws_subnet" "public_a" {
  vpc_id                  = aws_vpc.search_vpc.id
  cidr_block              = "10.0.20.0/24"
  availability_zone       = "us-east-1b"
  map_public_ip_on_launch = true

  tags = {
    Name = "search-subnet-public-a"
  }
}

resource "aws_subnet" "public_b" {
  vpc_id                  = aws_vpc.search_vpc.id
  cidr_block              = "10.0.2.0/24"
  availability_zone       = "us-east-1b"
  map_public_ip_on_launch = true

  tags = { Name = "search-subnet-public-b" }
}

# Private Subnets (for Lambda Processing & OpenSearch Cluster)
resource "aws_subnet" "private_a" {
  vpc_id            = aws_vpc.search_vpc.id
  cidr_block        = "10.0.10.0/24"
  availability_zone = "us-east-1a"

  tags = {
    Name = "search-subnet-private-a"
  }
}

resource "aws_subnet" "private_b" {
  vpc_id            = aws_vpc.search_vpc.id
  cidr_block        = "10.0.11.0/24"
  availability_zone = "us-east-1b"

  tags = {
    Name = "search-subnet-private-b"
  }
}


# ==========================================
# 3. ROUTING LOGIC
# ==========================================


# Public Route Table
resource "aws_route_table" "public_rt" {
  vpc_id = aws_vpc.search_vpc.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.igw.id
  }

  tags = { Name = "search-public-rt" }
}

resource "aws_route_table_association" "public_a_assoc" {
  subnet_id      = aws_subnet.public_a.id
  route_table_id = aws_route_table.public_rt.id
}

resource "aws_route_table_association" "public_b_assoc" {
  subnet_id      = aws_subnet.public_b.id
  route_table_id = aws_route_table.public_rt.id
}


# ==========================================
# 4. FIREWALLS (SECURITY GROUPS)
# ==========================================


resource "aws_security_group" "sg_search_api" {
  name        = "search-api-sg"
  description = "Allows incoming traffic to web gateway plane"
  vpc_id      = aws_vpc.search_vpc.id

  ingress {
    description = "Allow FastAPI dev port from anywhere"
    from_port   = 8000
    to_port     = 8000
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    description = "Allow all outbound connection routing"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "sg-search-api" }
}


resource "aws_security_group" "sg_pdf_processor" {
  name        = "pdf-processor-sg"
  description = "Isolated profile for asynchronous event worker"
  vpc_id      = aws_vpc.search_vpc.id

  # No Inbound Rules needed. Driven purely by event-polling queues.

  egress {
    description = "Allow outbound to VPC endpoints and cluster targets"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "sg-pdf-processor" }
}


# SG 3: Amazon OpenSearch Cluster
resource "aws_security_group" "sg_opensearch" {
  name        = "opensearch-cluster-sg"
  description = "Restricts data plane queries to trusted application services"
  vpc_id      = aws_vpc.search_vpc.id

  ingress {
    description     = "Secure HTTPS endpoint access from FastAPI backend"
    from_port       = 443
    to_port         = 443
    protocol        = "tcp"
    security_groups = [aws_security_group.sg_search_api.id]
  }

  ingress {
    description     = "Secure HTTPS endpoint access from Ingestion Lambda worker"
    from_port       = 443
    to_port         = 443
    protocol        = "tcp"
    security_groups = [aws_security_group.sg_pdf_processor.id]
  }

  egress {
    description = "Intra-cluster communication rule"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "sg-opensearch-cluster" }
}

# ==========================================
# 5. VPC ENDPOINTS
# ==========================================
resource "aws_vpc_endpoint" "s3_gateway" {
  vpc_id            = aws_vpc.search_vpc.id
  service_name      = "com.amazonaws.us-east-1.s3"
  vpc_endpoint_type = "Gateway"
  route_table_ids   = [aws_route_table.public_rt.id, aws_vpc.search_vpc.main_route_table_id]

  tags = {
    Name = "s3-vpc-endpoint"
  }
}


# ==========================================
# 5. ARCHITECTURAL LAYER EXPORTS
# ==========================================

output "vpc_id" {
  value = aws_vpc.search_vpc.id
}

output "private_subnet_ids" {
  value = [aws_subnet.private_a.id, aws_subnet.private_b.id]
}

output "opensearch_security_group_id" {
  value = aws_security_group.sg_opensearch.id
}