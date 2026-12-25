# Session 8 results (2026-12-25)

~~~
PASS  LocalStack is running with S3 available
PASS  terraform init succeeded (remote backend, lock mode: dynamodb)
PASS  terraform validate
PASS  module rejects retention_days=999 with our error message
PASS  plan creates exactly 5 resources (bucket, versioning, encryption, public access block, lifecycle)
PASS  applied: 4 resources in state - lifecycle rule skipped, LocalStack gap
PASS  state lives in the remote bucket, not on this laptop's disk
PASS  second plan: No changes
PASS  a second run is refused while the lock is held
PASS  after force-unlock the next run works
PASS  plan detects the drift (proposes to remove the Owner tag)
PASS  apply reverted the drift; plan is clean again
PASS  imported the existing bucket; plan reports No changes
PASS  after state rm, plan wants to CREATE a bucket that already exists (the danger)
PASS  recovered with terraform import; plan clean
PASS  prod configuration validates; apply is reserved for the pipeline
PASS  terraform.tfstate is git-ignored
PASS  .terraform.lock.hcl exists and will be committed
PASS  terraform fmt check passes (the CI gate)
PASS  terraform destroy finished; state is empty
~~~

## Notes
- Everything ran against LocalStack, a local fake AWS, as the manual allows. Credentials come from environment variables and are the dummy value 'test'.
- Remote state with locking: lock mode used was dynamodb. Two things are needed: encryption because state can contain secrets in plain text, and locking because two simultaneous applies on one state file corrupt it.
- The pipeline (.github/workflows/terraform.yml) always runs fmt, validate and a checkov scan. The plan and apply jobs are switched off until real cloud credentials exist (repository variable TF_PIPELINE_ENABLED).
- Not done here: terraform-docs and module tagging (TC 8.2), the multi-environment ADR (TC 8.3), a blocking policy gate with a custom rule (TC 8.4).
