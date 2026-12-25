# Runbook: Terraform state problems

State maps the code to real resources. Losing or corrupting it does not delete the cloud resources, but Terraform stops knowing they exist.

## 1. Corrupted or wrongly changed state
Symptoms: plan errors on reading state, or proposes to recreate things that exist.
1. Stop all applies (tell the team, pause the pipeline).
2. The state bucket has versioning on, so list earlier versions of the state object and restore the last good one (`aws s3api list-object-versions`, then copy that version back over the current key).
3. Run `terraform plan`. It must be clean, or differ only by what you expect.
4. If no good version exists, rebuild with `terraform import` for each resource, then iterate on the code until plan shows No changes.
Prevention: versioned state bucket, encryption, access limited to the pipeline role.

## 2. A lock left behind by a killed process
Symptom: `Error acquiring the state lock`, with a Lock Info ID, Who and Created time.
1. Read Who and Created. Ask that person or check the pipeline run: is the run really dead?
2. Only when you are sure nothing is running: `terraform force-unlock <ID from the error>`.
3. Re-run plan. Never force-unlock a live apply: two writers corrupt the state.

## 3. Accidental removal from state (terraform state rm)
Symptom: plan wants to CREATE something that already exists. Applying it would fail, or worse, create a duplicate.
1. Do not apply.
2. Restore: `terraform import <address> <real id>`, or put back the saved copy from `terraform state pull`.
3. Run plan until it reports No changes.
Always take `terraform state pull > backup.json` before any state surgery, and keep that file out of git (it can contain secrets).
