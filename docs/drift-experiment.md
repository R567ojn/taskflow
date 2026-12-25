# Drift experiment (2026-12-25)

Reality was changed behind Terraform's back: the bucket's tags were replaced with Owner=someone-else using the S3 API.

~~~

Warning: Deprecated Parameter

The parameter "dynamodb_table" is deprecated. Use parameter "use_lockfile"
instead.
module.artifact_store.aws_s3_bucket.this: Refreshing state... [id=taskflow-artifacts-dev]
module.artifact_store.aws_s3_bucket_versioning.this: Refreshing state... [id=taskflow-artifacts-dev]
module.artifact_store.aws_s3_bucket_server_side_encryption_configuration.this: Refreshing state... [id=taskflow-artifacts-dev]
module.artifact_store.aws_s3_bucket_public_access_block.this: Refreshing state... [id=taskflow-artifacts-dev]

Terraform used the selected providers to generate the following execution
plan. Resource actions are indicated with the following symbols:
  ~ update in-place

Terraform will perform the following actions:

  # module.artifact_store.aws_s3_bucket.this will be updated in-place
  ~ resource "aws_s3_bucket" "this" {
        id                          = "taskflow-artifacts-dev"
      ~ tags                        = {
          + "CostCentre"  = "platform"
          + "Environment" = "dev"
          + "ManagedBy"   = "terraform"
          - "Owner"       = "someone-else" -> null
          + "Project"     = "taskflow"
        }
      ~ tags_all                    = {
          + "CostCentre"  = "platform"
          + "Environment" = "dev"
          + "ManagedBy"   = "terraform"
          - "Owner"       = "someone-else" -> null
          + "Project"     = "taskflow"
        }
        # (12 unchanged attributes hidden)

        # (4 unchanged blocks hidden)
    }

Plan: 0 to add, 1 to change, 0 to destroy.
~~~

## Should the team codify the change or revert it?
Default answer: revert it. The code in the main branch is the single source of truth, and a change nobody reviewed is a risk, not an improvement. Terraform's plan proposed to restore the tags the code defines.

Exception: if the change was made on purpose to stop an incident, it is codified through a pull request after the incident, never left as a silent difference.

## Policy that should exist before the next incident
1. Console or CLI changes to managed resources are allowed only during a declared incident, and are recorded in the incident ticket.
2. Within one working day of the incident, the change is either codified in a reviewed pull request or reverted.
3. A scheduled plan (daily) runs against every environment and alerts on any difference, so drift is found in hours, not months.
