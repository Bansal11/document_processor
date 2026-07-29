# Smart Doc Scanner (High-Precision OCR)

An AI-powered document scanner for Indian KYC documents (Aadhaar, PAN) and travel vouchers (Hotel, Flight) using the state-of-the-art **Unlimited-OCR** model.

## 🚀 Key Features
- **Multi-Document & Multi-Page Support**: Automatically classifies and parses Aadhaar Cards, PAN Cards, Hotel Vouchers, and Flight Vouchers. Handles multi-page documents (e.g., long PDF vouchers) by processing images in a unified context.
- **High Precision**: Implements a unique **Hierarchical Contextual Parsing (HCP)** with **Self-Correction** loops to minimize LLM hallucinations.
- **AWS Deployment Ready**: Fully containerized with Terraform infrastructure for AWS ECS (GPU-enabled).
- **CI/CD Pipeline**: Automated deployment via GitHub Actions.

## 🧠 Unique Strategy: HCP + SCVV + CFBLV
To stand out in interviews, this project implements a 4-tier intelligence pipeline:
1.  **Macro-Classification (HCP Phase 1)**: Identifies document type to load correct domain context.
2.  **Domain-Specific Extraction (HCP Phase 2)**: Dynamic prompting tailored to document schemas (Aadhaar, PAN, etc.).
3.  **Self-Correction via Visual Verification (SCVV)**: A verification pass where the model cross-references its own extraction with the raw image to eliminate hallucinations.
4.  **Cross-Field Business Logic Validation (CFBLV)**: Programmable logic checks (e.g., Check-in < Check-out, PNR format, Aadhaar/PAN checksums).

## 📊 Performance & Precision
By combining LLM reasoning with traditional programmatic validation, we achieve significantly higher precision than standard "one-shot" OCR, especially on complex multi-page vouchers where spatial relationships matter.

## 💰 On-Demand & Zero-Idle Cost Strategy
To demonstrate advanced cloud-cost optimization, this project supports **SageMaker Asynchronous Inference**:
- **Scale-to-Zero**: The GPU infrastructure completely shuts down when there are no pending requests, resulting in **$0 idle cost**.
- **Async Queueing**: Requests are queued in an internal S3/SQS buffer. SageMaker automatically spins up `ml.g4dn` instances when a backlog is detected.
- **Cost Efficiency**: You only pay for the exact duration of the OCR processing (per-second billing), rather than paying for a 24/7 running server.

To deploy the on-demand stack:
```bash
cd terraform
terraform apply -target=aws_sagemaker_endpoint.ocr_endpoint
```

## 🛠️ Project Structure
```text
.
├── src/
│   ├── api/                # FastAPI Application
│   ├── processor/          # OCR Logic & HCP Strategy
│   └── infra/              # AWS Specific logic
├── terraform/              # Infrastructure as Code
├── .github/workflows/      # CI/CD Pipelines
├── vendor/Unlimited-OCR/   # Core OCR Model (Baidu)
└── scripts/                # Utility & Testing scripts
```

## 📦 Setup & Installation

### Local Development
1. Clone the repository with submodules:
   ```bash
   git clone --recursive <repo-url>
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the SGLang server (Requires NVIDIA GPU):
   ```bash
   python3 -m sglang.launch_server --model baidu/Unlimited-OCR --port 10000
   ```
4. Start the API:
   ```bash
   uvicorn src.api.main:app --port 8000
   ```

### AWS Deployment
1. **ECR Setup**: Create an ECR repository and push the docker image using the provided CI/CD workflow.
2. **Infrastructure**:
   ```bash
   cd terraform
   terraform init
   terraform apply
   ```

## 🚀 Deployment Guide

### Prerequisites
- AWS CLI configured with Administrator access.
- Terraform installed.
- GitHub repository with secrets: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`.

### 1. Infrastructure Setup (Terraform)
Choose your deployment mode:

#### Option A: High-Availability ECS (GPU-backed)
Best for steady traffic.
```bash
cd terraform
terraform init
terraform apply -target=aws_ecs_service.ocr_service
```

#### Option B: On-Demand SageMaker (Scale-to-Zero)
Best for interview demos & low-cost projects ($0 idle cost).
```bash
cd terraform
terraform init
terraform apply -target=aws_sagemaker_endpoint.ocr_endpoint
```

### 2. Build and Push Container
The CI/CD pipeline handles this on push, but to do it manually:
```bash
# Login to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <YOUR_ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com

# Build and Push
docker build -t smart-doc-scanner .
docker tag smart-doc-scanner:latest <YOUR_ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/smart-doc-scanner:latest
docker push <YOUR_ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/smart-doc-scanner:latest
```

### 3. CI/CD Activation
1. Push the code to your GitHub `main` branch.
2. Ensure the GitHub Actions secrets are set.
3. The workflow in `.github/workflows/aws.yml` will automatically update the ECS service.

## 🧪 Testing the Deployment
Once deployed, get the Load Balancer URL or SageMaker Endpoint and run:
```bash
python3 scripts/test_api.py --api_url http://<YOUR_LB_URL>/scan path/to/sample.jpg
```

## 🛡️ Validation
The system includes post-extraction validation for:
- **Aadhaar**: Verifies 12-digit numeric constraint.
- **PAN**: Verifies alphanumeric pattern (`[A-Z]{5}\d{4}[A-Z]{1}`).
- **Confidence Scoring**: Assigns a score based on validation passes.

---
*Developed for Interview Demonstration Purposes.*
