# Cloud Counter — projet DevOps / Kubernetes

App Python/Flask + Redis, conteneurisée avec Docker, déployée sur Kubernetes
(kind en local, gratuit), CI/CD GitHub Actions vers GHCR. C'est le projet
expliqué dans le podcast : ce dossier contient tous les fichiers prêts, pour
éviter le copier-coller depuis les notes.

## Démarrage (local, gratuit)

Prérequis : Docker, `kubectl`, `kind`, Git. Au moins 8 Go de RAM recommandés.

```bash
# 1. Construire et tester l'image
docker build -t cloud-counter:v1 .

# 2. Créer le cluster kind
kind create cluster --name devops --config kind.yaml
kind load docker-image cloud-counter:v1 --name devops

# 3. Ingress controller NGINX (version kind)
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/main/deploy/static/provider/kind/deploy.yaml
kubectl wait --namespace ingress-nginx --for=condition=ready pod \
  --selector=app.kubernetes.io/component=controller --timeout=120s

# 4. Déployer
kubectl apply -f k8s/
kubectl get pods -n cloud-counter --watch
```

Ajoute `127.0.0.1 cloud-counter.local` à ton fichier hosts, puis ouvre
http://cloud-counter.local — recharge plusieurs fois : le compteur monte et
le nom du Pod alterne (load balancing entre les 2 replicas).

## Tester la résilience

```bash
kubectl delete pod <un-pod> -n cloud-counter          # auto-réparation
kubectl scale deployment/cloud-counter -n cloud-counter --replicas=5
```

## Dépannage (dans cet ordre)

```bash
kubectl describe pod <pod> -n cloud-counter
kubectl logs <pod> -n cloud-counter
kubectl get endpoints -n cloud-counter
```

## Nettoyage

```bash
kind delete cluster --name devops
```

## Limites connues (à documenter dans ton portfolio)

- Le Secret est en base64 avec un mot de passe de démo — jamais un vrai secret dans Git.
- Redis n'a pas de volume persistant : le compteur repart à zéro si le Pod Redis redémarre.
- Serveur Flask de développement ; gunicorn serait l'étape production.

Extensions possibles : PVC/StatefulSet pour Redis, Helm + Argo CD (GitOps),
Prometheus/Grafana, Horizontal Pod Autoscaler, démo AKS d'une journée puis teardown.
