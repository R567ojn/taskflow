variable "retention_days" {
  type    = number
  default = 30
}

module "artifact_store" {
  source           = "../../modules/artifact-store"
  environment      = "dev"
  retention_days   = var.retention_days
  enable_lifecycle = var.enable_lifecycle
}

output "bucket_name" { value = module.artifact_store.bucket_name }

resource "aws_s3_bucket" "legacy" {
  bucket = "taskflow-legacy-demo"
}
