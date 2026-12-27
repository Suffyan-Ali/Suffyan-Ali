![Suffyan Ali, DevOps Engineer working with Kubernetes, Linux and AWS](assets/compute.jpg)

[Connect on LinkedIn](https://www.linkedin.com/in/suffyanali) · Karachi, Pakistan · Open to remote work and relocation

I am **Suffyan Ali**, a DevOps engineer with two years of hands-on Linux and DevOps experience. I managed **6–10 Linux servers** and automated routine checks with Python and Bash. During my internship at Al-Nafi, I built a Kubernetes development cluster on AWS EC2 with **one control plane and three workers**.

## [Kubernetes fieldwork · 25 hands-on projects](https://github.com/Suffyan-Ali/Suffyan-Ali/blob/main/KUBERNETES.md)

My labs pair a failure scenario with a diagram, runnable manifests and a test you can repeat on a laptop.

[Recover a stalled rollout](https://github.com/Suffyan-Ali/k8s-rollout-rescue) · [Verify a backup restore](https://github.com/Suffyan-Ali/Suffyan-Ali/tree/main/kubernetes/k8s-restore-drill) · [Model GPU placement](https://github.com/Suffyan-Ali/Suffyan-Ali/tree/main/kubernetes/k8s-gpu-binpack) · [View cluster tests](https://github.com/Suffyan-Ali/Suffyan-Ali/actions/workflows/kubernetes-labs.yml)

## Selected engineering work

**[Kubernetes deployment with Kustomize](https://github.com/Suffyan-Ali/kubernetes-gitops-automation)**  
I use [automated checks](https://github.com/Suffyan-Ali/kubernetes-gitops-automation/blob/main/check-routing.sh) to catch two common routing errors before deployment. The test renders a two-replica NGINX application and rejects a mismatched Service selector or target port.

**[Docker delivery pipeline](https://github.com/Suffyan-Ali/docker-cicd-demo)**  
My [GitHub Actions workflow](https://github.com/Suffyan-Ali/docker-cicd-demo/blob/main/.github/workflows/docker.yml) builds a Node.js image once, runs it as a non-root user and tests its HTTP endpoints. An eligible release uses the same image that passed the checks.

**[Linux server reports](https://github.com/Suffyan-Ali/ansible-projects/tree/main/ansible-server-report-project)**  
My [Ansible playbook](https://github.com/Suffyan-Ali/ansible-projects/blob/main/ansible-server-report-project/report-safe.yml) writes a private CSV for each inventory alias. A repeatable localhost test checks the file permissions and confirms that a second run makes no changes.

## Troubleshooting labs

- [Four GPUs are free. Why is the Pod still Pending?](gpu-fit.md) Compare two node layouts using a [Python simulator](gpu_fit.py). No GPU is required.
- [The Pods are Ready. Why is the Service unreachable?](service-selector.md) Trace a simulated selector mismatch through EndpointSlices.

## Tools I use

![Linux](assets/Linux.svg) ![Kubernetes](assets/Kubernetes.svg) ![AWS](assets/AWS.svg) ![CI/CD](assets/CI-CD.svg) ![Metrics](assets/Metrics.svg) ![Security](assets/Security.svg)

- **Systems and cloud** — RHEL, Ubuntu, CentOS, Debian, AWS EC2, EKS, IAM and VPC
- **Delivery** — Git, Docker, containerd, kubeadm, Jenkins, Terraform and Ansible
- **Operations** — Prometheus, Grafana, Node Exporter, RBAC and network policies

I hold a bachelor’s degree in Artificial Intelligence Operations. My current interests include GPU scheduling and reliability for AI workloads on Kubernetes.
