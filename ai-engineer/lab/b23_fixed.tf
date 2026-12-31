# Purpose: the same stack after the checks: the key from the secret store, two narrow roles, encrypted and kept logs, HTTPS only, the app reachable only through the load balancer, automatic rollback, a budget alarm, and the checks we skip written down with a reason.
terraform {
  required_providers { aws = { source = "hashicorp/aws", version = "~> 5.0" } }
}
provider "aws" { region = "ap-south-1" }

variable "project"     { default = "kaveri-assistant" }
variable "image_tag"   { type = string }
variable "vpc_id"      { type = string }
variable "public_subnet_ids"  { type = list(string) }
variable "private_subnet_ids" { type = list(string) }
variable "certificate_arn"    { type = string }
variable "alert_email"        { type = string }

locals { tags = { project = var.project, owner = "ai-team", ttl = "2027-03-31" } }

data "aws_caller_identity" "me" {}

resource "aws_kms_key" "app" {
  description         = "${var.project} logs, secret and images"
  enable_key_rotation = true
  policy = jsonencode({ Version = "2012-10-17", Statement = [
    { Sid = "account", Effect = "Allow", Principal = { AWS = "arn:aws:iam::${data.aws_caller_identity.me.account_id}:root" }, Action = "kms:*", Resource = "*" },
    { Sid = "logs", Effect = "Allow", Principal = { Service = "logs.ap-south-1.amazonaws.com" }, Action = ["kms:Encrypt*", "kms:Decrypt*", "kms:GenerateDataKey*", "kms:Describe*"], Resource = "*" }] })
  tags = local.tags
}

resource "aws_ecr_repository" "app" {
  name                 = var.project
  image_tag_mutability = "IMMUTABLE"                      # a tag means one image, for ever: what was tested is what runs
  image_scanning_configuration { scan_on_push = true }
  encryption_configuration {
    encryption_type = "KMS"
    kms_key         = aws_kms_key.app.arn
  }
  tags = local.tags
}

resource "aws_secretsmanager_secret" "model_key" {
  #checkov:skip=CKV2_AWS_57:the provider key is rotated by hand every 90 days (runbook R-12)
  name       = "${var.project}/model-api-key"
  kms_key_id = aws_kms_key.app.arn
  tags       = local.tags
}

resource "aws_cloudwatch_log_group" "app" {
  #checkov:skip=CKV_AWS_338:logs hold no prompts; 30 days is enough to debug, longer costs more
  name              = "/ecs/${var.project}"
  retention_in_days = 30
  kms_key_id        = aws_kms_key.app.arn
  tags              = local.tags
}

data "aws_iam_policy_document" "ecs_assume" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["ecs-tasks.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "execution" {                    # used by ECS to start the task: pull the image, read the secret, write logs
  name               = "${var.project}-execution"
  assume_role_policy = data.aws_iam_policy_document.ecs_assume.json
  tags               = local.tags
}

data "aws_iam_policy_document" "execution" {
  statement {
    actions   = ["secretsmanager:GetSecretValue"]
    resources = [aws_secretsmanager_secret.model_key.arn]
  }
  statement {
    actions   = ["kms:Decrypt"]
    resources = [aws_kms_key.app.arn]
  }
  statement {
    actions   = ["ecr:GetAuthorizationToken"]
    resources = ["*"]                                         # this one action has no narrower resource
  }
  statement {
    actions   = ["ecr:BatchGetImage", "ecr:GetDownloadUrlForLayer"]
    resources = [aws_ecr_repository.app.arn]
  }
  statement {
    actions   = ["logs:CreateLogStream", "logs:PutLogEvents"]
    resources = ["${aws_cloudwatch_log_group.app.arn}:*"]
  }
}

resource "aws_iam_role_policy" "execution" {
  role   = aws_iam_role.execution.id
  policy = data.aws_iam_policy_document.execution.json
}

resource "aws_iam_role" "task" {                         # used by the app itself: it needs nothing from AWS
  name               = "${var.project}-task"
  assume_role_policy = data.aws_iam_policy_document.ecs_assume.json
  tags               = local.tags
}

resource "aws_ecs_cluster" "main" {
  name = var.project
  setting {
    name  = "containerInsights"
    value = "enabled"
  }
  tags = local.tags
}

resource "aws_ecs_task_definition" "app" {
  family                   = var.project
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = "512"
  memory                   = "1024"
  execution_role_arn       = aws_iam_role.execution.arn
  task_role_arn            = aws_iam_role.task.arn
  container_definitions = jsonencode([{
    name                   = "app", image = "${aws_ecr_repository.app.repository_url}:${var.image_tag}", essential = true
    user                   = "1000"
    readonlyRootFilesystem = true
    portMappings           = [{ containerPort = 8000 }]
    secrets                = [{ name = "MODEL_API_KEY", valueFrom = aws_secretsmanager_secret.model_key.arn }]   # read when the task starts; not in this file, not in the image
    healthCheck            = { command = ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"], interval = 15, retries = 3 }
    logConfiguration       = { logDriver = "awslogs", options = { awslogs-group = aws_cloudwatch_log_group.app.name, awslogs-region = "ap-south-1", awslogs-stream-prefix = "app" } }
  }])
  tags = local.tags
}

resource "aws_security_group" "lb" {
  name        = "${var.project}-lb"
  description = "HTTPS from the internet to the load balancer"
  vpc_id      = var.vpc_id
  ingress {
    description = "HTTPS"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  egress {
    description = "to the app only"
    from_port   = 8000
    to_port     = 8000
    protocol    = "tcp"
    cidr_blocks = ["10.0.0.0/16"]
  }
  tags = local.tags
}

resource "aws_security_group" "app" {
  name        = "${var.project}-app"
  description = "the app: only the load balancer may call it"
  vpc_id      = var.vpc_id
  ingress {
    description     = "from the load balancer"
    from_port       = 8000
    to_port         = 8000
    protocol        = "tcp"
    security_groups = [aws_security_group.lb.id]
  }
  egress {
    description = "HTTPS out: the model provider, the secret store, the registry"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  tags = local.tags
}

resource "aws_lb" "web" {
  #checkov:skip=CKV_AWS_91:no access logs in this small setup; traces are kept in the app (B21)
  #checkov:skip=CKV_AWS_150:no deletion protection, so the whole stack can be torn down in one command
  #checkov:skip=CKV2_AWS_28:no web application firewall yet; listed in the risk register
  name                       = var.project
  load_balancer_type         = "application"
  subnets                    = var.public_subnet_ids
  security_groups            = [aws_security_group.lb.id]
  drop_invalid_header_fields = true
  tags                       = local.tags
}

resource "aws_lb_target_group" "app" {
  name        = var.project
  port        = 8000
  protocol    = "HTTP"                                    # inside the network only; TLS ends at the load balancer
  vpc_id      = var.vpc_id
  target_type = "ip"
  health_check { path = "/health" }
  tags        = local.tags
}

resource "aws_lb_listener" "https" {
  load_balancer_arn = aws_lb.web.arn
  port              = 443
  protocol          = "HTTPS"
  ssl_policy        = "ELBSecurityPolicy-TLS13-1-2-2021-06"
  certificate_arn   = var.certificate_arn
  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.app.arn
  }
}

resource "aws_ecs_service" "app" {
  name            = var.project
  cluster         = aws_ecs_cluster.main.id
  task_definition = aws_ecs_task_definition.app.arn
  desired_count   = 2
  launch_type     = "FARGATE"
  deployment_circuit_breaker {                             # a new version that keeps failing its health check is rolled back by itself
    enable   = true
    rollback = true
  }
  network_configuration {
    subnets          = var.private_subnet_ids
    security_groups  = [aws_security_group.app.id]
    assign_public_ip = false
  }
  load_balancer {
    target_group_arn = aws_lb_target_group.app.arn
    container_name   = "app"
    container_port   = 8000
  }
  tags = local.tags
}

resource "aws_budgets_budget" "monthly" {
  name         = "${var.project}-monthly"
  budget_type  = "COST"
  limit_amount = "150"
  limit_unit   = "USD"
  time_unit    = "MONTHLY"
  cost_filter {
    name   = "TagKeyValue"
    values = ["user:project$${var.project}"]
  }
  notification {
    comparison_operator        = "GREATER_THAN"
    threshold                  = 80
    threshold_type             = "PERCENTAGE"
    notification_type          = "FORECASTED"
    subscriber_email_addresses = [var.alert_email]
  }
}
