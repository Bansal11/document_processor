# SageMaker Asynchronous Inference (On-Demand GPU Deployment)
# This configuration allows for "Scale-to-Zero", meaning 0 cost when not in use.

resource "aws_sagemaker_model" "ocr_model" {
  name               = "smart-doc-ocr-model"
  execution_role_arn = aws_iam_role.sagemaker_role.arn

  primary_container {
    image = "${aws_ecr_repository.ocr_repo.repository_url}:latest"
    environment = {
      "SAGEMAKER_PROGRAM" = "src/api/main.py"
    }
  }
}

resource "aws_sagemaker_endpoint_configuration" "ocr_async_config" {
  name = "smart-doc-ocr-async-config"

  production_variants {
    variant_name           = "AllTraffic"
    model_name             = aws_sagemaker_model.ocr_model.name
    initial_instance_count = 1
    instance_type          = "ml.g4dn.xlarge"
  }

  async_inference_config {
    output_config {
      s3_output_path = "s3://${aws_s3_bucket.ocr_results.bucket}/outputs"
      
      # Notification for when processing is done
      notification_config {
        success_topic = aws_sns_topic.ocr_updates.arn
        error_topic   = aws_sns_topic.ocr_updates.arn
      }
    }
  }
}

resource "aws_sagemaker_endpoint" "ocr_endpoint" {
  name                 = "smart-doc-ocr-endpoint"
  endpoint_config_name = aws_sagemaker_endpoint_configuration.ocr_async_config.name
}

# Auto Scaling to Zero Logic
resource "aws_appautoscaling_target" "sagemaker_target" {
  max_capacity       = 2
  min_capacity       = 0
  resource_id        = "endpoint/${aws_sagemaker_endpoint.ocr_endpoint.name}/variant/AllTraffic"
  scalable_dimension = "sagemaker:variant:DesiredInstanceCount"
  service_namespace  = "sagemaker"
}

resource "aws_appautoscaling_policy" "sagemaker_scale_to_zero" {
  name               = "ScaleToZero"
  policy_type        = "TargetTrackingScaling"
  resource_id        = aws_appautoscaling_target.sagemaker_target.resource_id
  scalable_dimension = aws_appautoscaling_target.sagemaker_target.scalable_dimension
  service_namespace  = aws_appautoscaling_target.sagemaker_target.service_namespace

  target_tracking_scaling_policy_configuration {
    target_value = 0.5
    customized_metric_specification {
      metric_name = "ApproximateBacklogSizePerInstance"
      namespace   = "AWS/SageMaker"
      statistic   = "Average"
      dimensions {
        name  = "EndpointName"
        value = aws_sagemaker_endpoint.ocr_endpoint.name
      }
    }
    scale_in_cooldown  = 300 # Wait 5 mins before scaling to 0
    scale_out_cooldown = 0
  }
}

# S3 Bucket for Async Results
resource "aws_s3_bucket" "ocr_results" {
  bucket = "smart-doc-ocr-results-${uuid()}"
}

resource "aws_sns_topic" "ocr_updates" {
  name = "ocr-processing-updates"
}

# IAM Role for SageMaker
resource "aws_iam_role" "sagemaker_role" {
  name = "sagemaker-ocr-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action = "sts:AssumeRole"
      Effect = "Allow"
      Principal = { Service = "sagemaker.amazonaws.com" }
    }]
  })
}

resource "aws_iam_role_policy_attachment" "sagemaker_full" {
  role       = aws_iam_role.sagemaker_role.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSageMakerFullAccess"
}
