"""
4. AWS Infrastructure Setup Summary
In the interview, describe the setup using these architectural layers:

A. Network & Security (VPC)
Security Groups: * RabbitMQ EC2: Allow Inbound Port 5672 (AMQP) and 15672 (Management UI) only from the Private IPs of FastAPI and Worker instances.

FastAPI EC2: Allow Inbound Port 80/443 from the Load Balancer.

Internal Routing: All traffic stays within the Private VPC using Private IPs to avoid data transfer costs and security risks.

B. Instance Strategy
FastAPI: Use t3.medium instances. They are cheap and stay responsive because they offload work.

Worker (Telemetry/Alerts): Use t3.small instances; these handle many light tasks.

Worker (Analytics): Use c5.xlarge or similar Compute-optimized instances for heavy data processing (PySpark).

C. Execution Commands
On your separate EC2s, you start the workers by "subscribing" to their specific queues:

EC2 B (Light): celery -A worker worker -Q telemetry_queue,critical_alerts

EC2 C (Heavy): celery -A worker worker -Q heavy_data_queue --concurrency=2

Strategic Talking Point for Barjinder:
By separating the tasks into different queues (telemetry_queue vs heavy_data_queue), we prevent Head-of-Line Blocking. If we have 1,000 analytics jobs running, our critical 5G alerts aren't stuck waiting—they are picked up by the dedicated 'Alert' workers on the separate EC2 instance immediately."

"""