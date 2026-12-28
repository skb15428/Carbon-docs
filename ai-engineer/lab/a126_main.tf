# Purpose: how it looks in real Terraform, here for AWS: a place for documents, a queue, a role with narrow rights, and two sheets of values. Written, not run here: for that you need a cloud account.
terraform {
  required_version = ">= 1.11"
  backend "s3" {                                  # the memory lies outside, with a lock
    bucket       = "shop-tfstate"
    key          = "assistant/live.tfstate"
    region       = "ap-south-1"
    use_lockfile = true
  }
}

variable "env"       { type = string }            # test or live: from test.tfvars or live.tfvars
variable "model_arn" { type = string }

resource "aws_s3_bucket" "docs" {
  bucket = "shop-${var.env}-docs"
  tags   = { team = "assistant", env = var.env }  # for the bill
  lifecycle { prevent_destroy = true }            # never delete the documents by mistake
}

resource "aws_sqs_queue" "ingest" {
  name                       = "shop-${var.env}-ingest"
  visibility_timeout_seconds = 600                # deadline of a job, see topic 124
}

resource "aws_iam_role" "worker" {
  name = "shop-${var.env}-worker"
  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = "sts:AssumeRole", Principal = { Service = "ecs-tasks.amazonaws.com" } }]
  })
}

resource "aws_iam_role_policy" "worker" {
  role = aws_iam_role.worker.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Effect = "Allow", Action = ["s3:GetObject"], Resource = "${aws_s3_bucket.docs.arn}/*" },
      { Effect = "Allow", Action = ["bedrock:InvokeModel"], Resource = var.model_arn },
      { Effect = "Allow", Action = ["sqs:ReceiveMessage", "sqs:DeleteMessage"], Resource = aws_sqs_queue.ingest.arn }
    ]
  })
}

output "queue_url" { value = aws_sqs_queue.ingest.url }
