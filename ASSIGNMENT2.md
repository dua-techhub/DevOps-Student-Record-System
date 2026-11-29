# Major Assignment 2 — Cloud-native deployment
Extension of the Student Record System, using branch assignment-2. Individual project. No live AWS provisioning or scan success is claimed.

## Terraform
Use authorized AWS credentials and SSH key. Set admin_cidr to your own public IPv4 /32.
cd terraform; terraform init; terraform validate; terraform plan -out=lab.tfplan; terraform apply lab.tfplan
Record public_ip. Keep local state private and retain .terraform.lock.hcl.

## Ansible
Copy inventory.example.ini to inventory.ini locally; substitute VM IP. Verify SSH host key. Run from ansible/: ansible-playbook -i inventory.ini site.yml twice. Capture recap; second run should normally have changed=0 (cache updates may change).
K3s includes metrics-server and ServiceLB; Docker is installed separately. The K3s container runtime is containerd.

## Kubernetes
On an authorized workstation, build and publish a SHA-tagged k8s/Dockerfile image (security workflow does this if scans pass). Ensure package visibility or create imagePullSecret on VM.
Copy repository to VM. Use sudo k3s kubectl. Create namespace student. Create student-secrets with DB_PASSWORD and API_TOKEN using generated URL-safe random values (never commit them). Apply k8s/deployment.yaml; then set image deployment/student-api api=ghcr.io/dua-techhub/devops-student-record-system:VERIFIED_SHA -n student. Check rollout, pods, svc and hpa. Use SSH tunnel to VM port 8000; SSH is only inbound firewall rule.
Generate controlled load from a temporary in-cluster pod and watch HPA; delete load pod after observation. CPU scaling is not guaranteed on a lightly loaded API.

## Monitoring
Install Helm from official instructions. Use kubeconfig /etc/rancher/k3s/k3s.yaml as root on VM. helm repo add prometheus-community https://prometheus-community.github.io/helm-charts; helm repo update; helm upgrade --install monitor prometheus-community/kube-prometheus-stack -n monitoring --create-namespace -f monitoring/values.yaml. Record installed chart version. Apply monitoring/student-monitor.yaml and monitoring/dashboard.yaml. Port-forward Grafana service to localhost and tunnel via SSH; use generated admin secret. Inspect CPU, memory, request rate and alert rule. Do not expose Grafana publicly.

## DevSecOps
Workflow runs Semgrep and Trivy; publishing is blocked by detected findings. Initial review: student endpoints lacked authentication and explicit JSON body size limits in Assignment 1. Wrapper adds bearer token checks and 16 KiB request limit; verify with requests. No scanner-confirmed before/after result until actual scan logs are collected. Do not use real student records.

## Cost and cleanup
Illustrative hourly VM $0.0832, disk $0.08/GB-month and public IPv4 $0.005/hour; verify live region prices. 730 hours: $60.74 + $2.40 + $3.65 = $66.79 before transfer/tax. 8 hours compute/IP: about $0.71 plus prorated storage. Destroy only assignment resources after demo, from terraform/: terraform plan -destroy -out=destroy.tfplan; terraform apply destroy.tfplan; terraform state list. Save genuine destroy evidence.
