# LocalStack (a local fake AWS). For real AWS, delete everything except region.
# Credentials come from the environment (AWS_ACCESS_KEY_ID and friends), never from code.
provider "aws" {
  region                      = "eu-west-1"
  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true
  s3_use_path_style           = true
  endpoints {
    s3       = "http://localhost:4566"
    sts      = "http://localhost:4566"
    dynamodb = "http://localhost:4566"
  }
}
