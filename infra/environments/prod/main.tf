provider "aws" {
  region = "eu-west-1"
}

module "artifact_store" {
  source         = "../../modules/artifact-store"
  environment    = "prod"
  retention_days = 90
}
