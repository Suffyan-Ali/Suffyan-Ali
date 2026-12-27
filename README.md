![Suffyan Ali, DevOps Engineer working with Kubernetes, Linux and AWS](assets/compute.jpg)

[Connect on LinkedIn](https://www.linkedin.com/in/suffyanali) · Karachi, Pakistan · Open to remote work and relocation

I am **Suffyan Ali**, a DevOps engineer with two years of hands-on Linux and DevOps experience. I managed **6–10 Linux servers** and automated routine checks with Python and Bash. During my internship at Al-Nafi, I built a Kubernetes development cluster on AWS EC2 with **one control plane and three workers**.

## Selected engineering work

**[Kubernetes deployment with Kustomize](https://github.com/Suffyan-Ali/kubernetes-gitops-automation)**  
The [root configuration](https://github.com/Suffyan-Ali/kubernetes-gitops-automation/blob/main/kustomization.yaml) groups a two-replica NGINX Deployment and a ClusterIP Service in one namespace. Follow the selectors from the Service to the Pods.

**[Docker delivery pipeline](https://github.com/Suffyan-Ali/docker-cicd-demo)**  
The [GitHub Actions workflow](https://github.com/Suffyan-Ali/docker-cicd-demo/blob/main/.github/workflows/docker.yml) tests a Node.js application and checks the running container’s health endpoint before the publish job.

**[Linux server reports](https://github.com/Suffyan-Ali/ansible-projects/tree/main/ansible-server-report-project)**  
An [Ansible playbook](https://github.com/Suffyan-Ali/ansible-projects/blob/main/ansible-server-report-project/playbook.yml) runs a Python collector on remote hosts and retrieves a CSV from each machine.

## Troubleshooting labs

- [Four GPUs are free. Why is the Pod still Pending?](gpu-fit.md) Compare two node layouts using a [Python simulator](gpu_fit.py). No GPU is required.
- [The Pods are Ready. Why is the Service unreachable?](service-selector.md) Trace a simulated selector mismatch through EndpointSlices.

## Tools I use

![Linux](assets/Linux.svg) ![Kubernetes](assets/Kubernetes.svg) ![AWS](assets/AWS.svg) ![CI/CD](assets/CI-CD.svg) ![Metrics](assets/Metrics.svg) ![Security](assets/Security.svg)

- **Systems and cloud** — RHEL, Ubuntu, CentOS, Debian, AWS EC2, EKS, IAM and VPC
- **Delivery** — Git, Docker, containerd, kubeadm, Jenkins, Terraform and Ansible
- **Operations** — Prometheus, Grafana, Node Exporter, RBAC and network policies

I hold a bachelor’s degree in Artificial Intelligence Operations. My current interests include GPU scheduling and reliability for AI workloads on Kubernetes.
