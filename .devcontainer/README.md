# OpsPilot

A hands-on DevOps project: small Python services, containerised, deployed to Kubernetes
with GitOps, monitored end to end, and given an AI Copilot that explains what's going wrong.

## Roadmap

| Step | What | Where it runs |
|---|---|---|
| 1 | Repo + Codespaces dev container | Laptop / GitHub |
| 2–3 | Python apps (FastAPI) + AI Copilot | Laptop |
| 4 | Docker images | Codespaces |
| 5–6 | CI/CD + AI failure explainer | GitHub Actions |
| 7–10 | kind, Helm, monitoring, Argo CD, Kyverno | Codespaces |
| 11 | AKS on Azure with Terraform | Azure |

## Dev setup

- **Laptop:** write code, Git, run Python apps with `uvicorn`.
- **Codespaces:** open this repo in a codespace. `.devcontainer/devcontainer.json` installs
  Docker, kind, kubectl, Helm, Terraform, Azure CLI and gh automatically.