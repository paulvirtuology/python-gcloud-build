# Tutoriel Python & Google Cloud Build

Exemple progressif d'utilisation de **Google Cloud Build** avec Python : de l'exécution d'un simple script jusqu'à un pipeline CI/CD complet (Lint, Tests Pytest, Docker, Artifact Registry et déploiement Cloud Run).

## Prérequis

1. Un projet Google Cloud actif avec la facturation activée.
2. Le SDK [Google Cloud CLI (`gcloud`)](https://cloud.google.com/sdk/docs/install) installé.
3. Initialiser votre environnement :

```bash
gcloud auth login
gcloud config set project VOTRE_PROJECT_ID
```

4. Activer les API nécessaires :

```bash
gcloud services enable \
  cloudbuild.googleapis.com \
  artifactregistry.googleapis.com \
  run.googleapis.com
```

---

## Niveau 1 : Exécuter un script Python simple

Ce premier exemple lance un conteneur éphémère Python 3.12 sur Cloud Build et exécute `hello.py`.

```bash
gcloud builds submit --config=cloudbuild.simple.yaml .
```

**Points clés de `cloudbuild.simple.yaml` :**
* `logging: CLOUD_LOGGING_ONLY` évite d'avoir besoin d'un bucket Cloud Storage dédié aux logs (utile avec des comptes de service restreints).
* `timeout: 120s` coupe automatiquement le job en cas de blocage.

---

## Niveau 2 : Pipeline CI/CD complet (Tests + Build + Cloud Run)

### 1. Créer le dépôt Artifact Registry
Avant de pousser une image Docker, créez un registre dans votre région :

```bash
gcloud artifacts repositories create python-apps \
  --repository-format=docker \
  --location=europe-west1 \
  --description="Images Docker Python"
```

### 2. Autoriser le compte de service Cloud Build à déployer sur Cloud Run
Récupérez le numéro de projet et accordez les rôles `Cloud Run Admin` et `Service Account User` :

```bash
PROJECT_NUMBER=$(gcloud projects describe$(gcloud config get-value project) --format='value(projectNumber)')
CB_SA="${PROJECT_NUMBER}-compute@developer.gserviceaccount.com"

gcloud projects add-iam-policy-binding $(gcloud config get-value project) \
  --member="serviceAccount:${CB_SA}" \
  --role="roles/run.admin"

gcloud projects add-iam-policy-binding $(gcloud config get-value project) \
  --member="serviceAccount:${CB_SA}" \
  --role="roles/iam.serviceAccountUser"
```

### 3. Lancer le pipeline manuellement
En lancement manuel hors déclencheur Git, fournissez une valeur pour `SHORT_SHA` :

```bash
gcloud builds submit \
  --config=cloudbuild.yaml \
  --substitutions=SHORT_SHA=local-v1,_REGION=europe-west1 .
```

---

## Niveau 3 : Automatiser avec un Trigger GitHub

1. Ouvrez la console **Cloud Build > Déclencheurs (Triggers)**.
2. Connectez votre dépôt GitHub `paulvirtuology/python-gcloud-build`.
3. Configurez le déclencheur :
   * **Événement :** Push sur la branche `^main$`
   * **Configuration :** Fichier Cloud Build (`cloudbuild.yaml`)
4. Chaque `git push` exécutera automatiquement Ruff, Pytest, le build Docker et mettra à jour votre service Cloud Run.

---

## Nettoyage (Éviter les coûts)

```bash
gcloud run services delete hello-cloud-build --region=europe-west1 --quiet
gcloud artifacts repositories delete python-apps --location=europe-west1 --quiet
```