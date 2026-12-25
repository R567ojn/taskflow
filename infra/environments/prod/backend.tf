terraform {
  backend "s3" {
    bucket         = "REPLACE-WITH-YOUR-TFSTATE-BUCKET"
    key            = "taskflow/prod/terraform.tfstate"
    region         = "eu-west-1"
    dynamodb_table = "terraform-locks"
    encrypt        = true
  }
}
