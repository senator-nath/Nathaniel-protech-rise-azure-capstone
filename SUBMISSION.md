# Protech Rise - Azure Capstone Submission

**Student:** Nathaniel Osana
**Repository:** https://github.com/senator-nath/Nathaniel-protech-rise-azure-capstone

## Architecture Diagram

```mermaid
flowchart TB
  subgraph RG["Resource Group: rg-protech-rise-nathaniel-lab (eastus)"]
    subgraph VNET["VNet: vm-protech-nathanielVNET (10.0.0.0/16)"]
      NSG["NSG: vm-protech-nathanielNSG (Internet SSH Blocked)"]
      VM["Linux VM: vm-protech-nathaniel (Ubuntu 22.04, 10.0.0.4)"]
      NSG --- VM
    end
    ST["Storage Account: stprotechnath18866 (Private Blob: docs/sample-doc.txt)"]
    WEB["App Service Web App: app-protech-nathaniel-18882 (HTTPS / & /health)"]
    MON["Azure Monitor Alert: alert-vm-high-cpu (CPU > 80%)"]
    RSV["Recovery Services Vault: rsv-protech-nathaniel (VM Backup)"]
    MON --> VM
    RSV --> VM
  end
```

## Task 1 - Clone Starter and Check Azure
- Cloned repository and confirmed active subscription (`Azure subscription 1`, state `Enabled`) via `az account show`.
- Evidence: [01-account.txt](evidence/01-account.txt)

## Task 2 - Create and Tag a Resource Group
- Created dedicated resource group `rg-protech-rise-nathaniel-lab` in `eastus` with tags `project=protech-rise`, `env=lab`, `owner=nathaniel`.
- Command: `az group create --name rg-protech-rise-nathaniel-lab --location eastus --tags project=protech-rise env=lab owner=nathaniel`
- Evidence: [02-resource-group-location-and-tags.png](evidence/02-resource-group-location-and-tags.png)

## Task 3 - Deploy a Linux Virtual Machine
- Deployed Ubuntu 22.04 VM `vm-protech-nathaniel` (`Standard_D2as_v4`) with `--nsg-rule NONE` and ran guest OS checks via `az vm run-command invoke`.
- Evidence: [03-vm-overview-running.png](evidence/03-vm-overview-running.png) | [03-vm-guest-output.txt](evidence/03-vm-guest-output.txt)

## Task 4 - Inspect the VM Network
- **Network Inventory:** VNet `vm-protech-nathanielVNET` (`10.0.0.0/16`), Subnet `vm-protech-nathanielSubnet` (`10.0.0.0/24`), NIC `vm-protech-nathanielVMNic`, Private IP `10.0.0.4`, Public IP `20.42.17.114`, NSG `vm-protech-nathanielNSG`.
- **SSH Check:** No custom inbound rule allows port 22; default rule `DenyAllInBound` (priority 65500) blocks direct Internet SSH.
- Evidence: [04-vm-network-inventory.txt](evidence/04-vm-network-inventory.txt) | [04-vm-network-nsg-rules.png](evidence/04-vm-network-nsg-rules.png)

## Task 5 - Store a File in Private Blob Storage
- Created storage account `stprotechnath18866` (`Standard_LRS`, public blob access disabled), assigned `Storage Blob Data Contributor`, created private container `docs`, and uploaded `sample-doc.txt` with `--auth-mode login`.
- Authenticated list succeeded (`sample-doc.txt`, 51 bytes); anonymous `curl` request failed with `HTTP/1.1 409 PublicAccessNotPermitted`.
- Evidence: [05-blob-storage-auth-and-anonymous-denied.txt](evidence/05-blob-storage-auth-and-anonymous-denied.txt)

## Task 6 - Deploy the Sample Web App
- Deployed Python 3.11 Flask app (`app/app.py`) to Azure App Service (`app-protech-nathaniel-18882`, plan `asp-protech-nathaniel`, F1 Linux).
- Verified live HTTPS homepage and `/health` endpoint returning `HTTP/1.1 200 OK` (`{"service":"protech-rise-webapp","status":"healthy"}`).
- Evidence: [06-webapp-homepage-https.png](evidence/06-webapp-homepage-https.png) | [06-webapp-health-response.txt](evidence/06-webapp-health-response.txt)

## Task 7 - View Metrics and Create an Alert
- Inspected `Percentage CPU` (Avg) for `vm-protech-nathaniel` in Azure Monitor.
- Created metric alert rule `alert-vm-high-cpu` scoped to `vm-protech-nathaniel` with condition `Percentage CPU > 80` (5-minute window, Severity 2).
- Evidence: [07-vm-metrics-cpu.png](evidence/07-vm-metrics-cpu.png) | [07-alert-rule-scope-and-condition.png](evidence/07-alert-rule-scope-and-condition.png)

## Task 8 - Troubleshoot and Retest
- **Symptom:** Requests to `https://app-protech-nathaniel-18882.azurewebsites.net/health` failed with `HTTP/1.1 403 Site Disabled`.
- **Check:** Checked Web App status via `az webapp show`, which reported `State: Stopped`.
- **Cause:** The App Service Web App instance was in a stopped state.
- **Fix:** Started the Web App using `az webapp start -g rg-protech-rise-nathaniel-lab -n app-protech-nathaniel-18882`.
- **Retest:** Re-checked `az webapp show` (`State: Running`) and `/health`, which returned `HTTP/1.1 200 OK` with `{"service":"protech-rise-webapp","status":"healthy"}`.
- Evidence: [08-troubleshooting-before-and-after.txt](evidence/08-troubleshooting-before-and-after.txt)

## Task 9 - Back Up One Workload (Option A: Linux VM)
- Created Recovery Services vault `rsv-protech-nathaniel` (`eastus`), enabled VM backup for `vm-protech-nathaniel` (`DefaultPolicy`), ran an on-demand backup, and verified recovery point `122091028657345` (`2027-01-01T09:55:11Z`, `FileSystemConsistent`).
- **Restore Verification Plan:** The recovery point contains the VM OS disk snapshot and VM configuration at backup time. To verify a restore safely without impacting production, I would restore the recovery point as a new isolated VM or managed disk in a separate test subnet, start it, and run `az vm run-command invoke` to confirm OS boot and file integrity.
- Evidence: [09-vm-backup-recovery-point.png](evidence/09-vm-backup-recovery-point.png) | [09-vm-backup-recovery-point.txt](evidence/09-vm-backup-recovery-point.txt)

## Task 10 - Submit Evidence and Clean Up
- Stopped VM backup protection (`DeleteBackupData` completed) and deleted the VM, OS disk, NIC, Public IP, NSG, VNet, Storage Account, Web App, App Service Plan, and Monitor Alert rule.
- **Remaining Backup Vault Note:** `rsv-protech-nathaniel` has Azure AlwaysOn soft delete enabled, which retains the stopped backup item for 14 days at no cost before allowing vault deletion. As subscription owner, Nathaniel Osana will delete the empty vault and resource group once Azure purges the soft-deleted item.
- Evidence: [10-cleanup-record.txt](evidence/10-cleanup-record.txt)
