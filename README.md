# house-price-devops

`house-price-devops` is a beginner-friendly but industry-style end-to-end MLOps + DevOps project that predicts California house prices with a very simple `sklearn` model and automates delivery with Docker, GitHub webhooks, Jenkins, Kubernetes (K3s), Terraform, and AWS EC2.

The ML part stays intentionally small so the infrastructure flow stays easy to understand.

---

## Project Overview

This project trains a `LinearRegression` model on the built-in California housing dataset, serves predictions through FastAPI, and packages the app in Docker. Jenkins watches GitHub pushes through a webhook, builds and pushes a DockerHub image, and then updates the Kubernetes deployment on a K3s cluster running on EC2.

The goal is to show a realistic CI/CD path without making the ML logic complicated.

---

## Architecture Diagram

```text
Developer
   |
   | git push
   v
GitHub
   |
   | webhook: /github-webhook/
   v
Jenkins (Docker container on EC2)
   |
   | docker build -> docker push
   v
DockerHub
   |
   | kubectl apply + rollout restart
   v
K3s on EC2
   |
   v
FastAPI app (2 replicas)
   |
   v
Simple HTML UI + JSON API
```

---

## Tools Used

- Python
- FastAPI
- scikit-learn
- Docker
- DockerHub
- GitHub Webhooks
- Jenkins
- Kubernetes / K3s
- Terraform
- AWS EC2

---

## Folder Structure

```text
house-price-devops/
├── app/
│   ├── main.py
│   ├── train.py
│   ├── model.pkl
│   ├── requirements.txt
│   ├── templates/
│   │   └── index.html
│   └── static/
├── Dockerfile
├── Jenkinsfile
├── deployment.yaml
├── service.yaml
├── terraform/
│   ├── main.tf
│   ├── variables.tf
│   ├── outputs.tf
│   └── provider.tf
├── .gitignore
├── README.md
└── docker-compose.yml
```

---

## Local Setup

### Prerequisites

- Python 3.11+
- Docker
- Optional: Docker Compose

### Install Python dependencies

```bash
cd app
pip install -r requirements.txt
```

---

## Train Model

Run the training script to generate `model.pkl`.

```bash
cd app
python train.py
```

The script:

1. Loads the California housing dataset.
2. Trains a `LinearRegression` model.
3. Saves the model as `model.pkl`.

---

## Run FastAPI Locally

```bash
cd app
uvicorn main:app --host 0.0.0.0 --port 8000
```

Open:

- JSON API: `http://127.0.0.1:8000/`
- HTML UI: `http://127.0.0.1:8000/ui`

---

## Docker Build Instructions

Build the image:

```bash
docker build -t house-price-api:latest .
```

Run the container:

```bash
docker run -p 8000:8000 house-price-api:latest
```

---

## Push to GitHub

Typical flow:

```bash
git init
git add .
git commit -m "Initial house price devops project"
git branch -M main
git remote add origin https://github.com/<your-org>/<your-repo>.git
git push -u origin main
```

---

## Terraform Deployment

Terraform provisions:

- one Ubuntu EC2 instance
- one security group
- an SSH key pair from your public key

### Usage

```bash
cd terraform
terraform init
terraform plan
terraform apply
```

### Important variables

- `aws_region`
- `instance_type`
- `key_name`
- `public_key`
- `allowed_cidr`

The public IP is printed in the outputs after apply.

---

## Install Docker on EC2

On the EC2 instance:

```bash
sudo apt-get update
sudo apt-get install -y ca-certificates curl gnupg
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo usermod -aG docker ubuntu
```

Log out and back in after adding the user to the `docker` group.

---

## Install K3s on EC2

Install the single-node cluster directly on the EC2 host:

```bash
curl -sfL https://get.k3s.io | sh -
sudo kubectl get nodes
```

Copy the kubeconfig if you want to use it outside the node:

```bash
sudo cat /etc/rancher/k3s/k3s.yaml
```

---

## Run Jenkins Container

Jenkins runs in Docker and must use the host Docker daemon through the socket mount.

```bash
docker run -d \
  --name jenkins \
  -p 8080:8080 \
  -p 50000:50000 \
  -v jenkins_home:/var/jenkins_home \
  -v /var/run/docker.sock:/var/run/docker.sock \
  jenkins/jenkins:lts-jdk17
```

The Docker socket mount is required so Jenkins can build images without Docker-in-Docker.

To let Jenkins deploy to K3s, make sure the container can read the cluster kubeconfig and has `kubectl` available in its PATH. On the EC2 host, a common approach is to mount `/etc/rancher/k3s/k3s.yaml` into the Jenkins container and export `KUBECONFIG` inside the job.

---

## Configure GitHub Webhook

In your GitHub repository:

1. Open **Settings**.
2. Go to **Webhooks**.
3. Click **Add webhook**.
4. Set the payload URL to:

```text
http://<jenkins-server>:8080/github-webhook/
```

5. Set content type to `application/json`.
6. Choose **Just the push event**.
7. Save the webhook.

On the Jenkins job side, enable the GitHub webhook trigger so the push event starts the pipeline automatically.

---

## Configure Jenkins Pipeline

Create a Pipeline job in Jenkins and point it to this repository.

Recommended settings:

- **Pipeline script from SCM**
- Git repository URL: your GitHub repo
- Branch: `main`
- Webhook trigger enabled

The pipeline stages are:

1. clone repository
2. build Docker image
3. login to DockerHub
4. push DockerHub image
5. deploy to Kubernetes

---

## Configure DockerHub Credentials

Create a Jenkins credential with:

- **Kind**: Username with password
- **ID**: `dockerhub-creds`

Use your DockerHub username and password or access token.

The Jenkinsfile reads the credential at runtime and never stores the password in source control.

---

## Kubernetes Deployment

Apply the manifests manually or through Jenkins:

```bash
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml
kubectl rollout restart deployment house-price-api
```

The service uses `NodePort` so you can reach the app externally on the node port.

---

## Access Application

- FastAPI JSON endpoint: `http://<ec2-public-ip>:8000/`
- HTML UI endpoint: `http://<ec2-public-ip>:8000/ui`
- Kubernetes NodePort: `http://<ec2-public-ip>:30080`

---

## CI/CD Workflow Explanation

1. A developer pushes code to GitHub.
2. GitHub sends a webhook to Jenkins.
3. Jenkins checks out the latest repository state.
4. Jenkins builds the Docker image.
5. Jenkins logs in to DockerHub using credentials.
6. Jenkins pushes the image to DockerHub.
7. Jenkins applies the Kubernetes manifests.
8. Jenkins restarts the deployment so the new image is pulled.
9. K3s starts fresh pods with the updated container image.

This gives a realistic deployment path while keeping the application itself simple.

---

## Troubleshooting Section

### Docker build fails

- Check that `app/model.pkl` exists.
- Run `python app/train.py` again.
- Confirm Docker has internet access for package installation.

### Jenkins cannot run docker commands

- Confirm `/var/run/docker.sock` is mounted into the Jenkins container.
- Confirm the Jenkins container has the Docker CLI installed.
- Confirm the Jenkins user can access the socket.

### Kubernetes rollout does not update

- Verify the image tag in `deployment.yaml`.
- Confirm DockerHub credentials are correct.
- Check `kubectl get pods` and `kubectl describe deployment house-price-api`.

### Webhook does not trigger Jenkins

- Confirm the GitHub webhook URL is correct.
- Make sure Jenkins is reachable from GitHub.
- Check that the Jenkins job has the GitHub webhook trigger enabled.

### FastAPI returns 500 on prediction

- Make sure `model.pkl` was trained with the same feature order used by the API.
- Confirm the input values match the Pydantic validation rules.

---

## Future Improvements

- Add model versioning.
- Add MLflow tracking.
- Add proper image tagging for each Git commit.
- Add Terraform outputs for Jenkins and K3s bootstrap scripts.
- Add monitoring and logging stack.
- Add HTTPS and a real ingress controller.
