# Budget Bot WhatsApp

Bot WhatsApp de suivi de budget propulsé par l'IA. Envoyez vos dépenses par message vocal ou texte, et elles sont automatiquement catégorisées et enregistrées dans Google Sheets.

## Fonctionnalités

- **Messages texte** : "J'ai payé 15 euros pour une pizza ce midi"
- **Messages vocaux** : Transcription automatique via Whisper
- **Catégorisation IA** : Claude comprend le français et catégorise vos dépenses
- **Google Sheets** : Tableau automatique créé pour chaque utilisateur
- **Bilan mensuel** : Résumé des dépenses par catégorie
- **Abonnement** : 7 jours d'essai gratuit, puis 2€/mois via Stripe

## Catégories de dépenses

Nourriture, Transport, Logement, Loisirs, Santé, Shopping, Abonnements, Autre

## Stack technique

- **Python 3.11+** / FastAPI
- **WhatsApp Cloud API** (Meta)
- **Claude API** (Anthropic) — Parsing et catégorisation
- **OpenAI Whisper** — Transcription vocale
- **Google Sheets** (gspread)
- **Stripe** — Paiements
- **SQLAlchemy** + SQLite/PostgreSQL

## Installation

### Prérequis

- Python 3.11+
- Un compte Meta Business (WhatsApp Cloud API)
- Une clé API Anthropic
- Une clé API OpenAI
- Un projet Google Cloud avec Sheets API activée
- Un compte Stripe

### 1. Cloner le projet

```bash
git clone https://github.com/Ass4sin/Bot_whatsapp.git
cd Bot_whatsapp
```

### 2. Installer les dépendances

```bash
pip install -e ".[dev]"
```

### 3. Configurer les variables d'environnement

```bash
cp .env.example .env
# Remplir les variables dans .env
```

### 4. Configurer WhatsApp Cloud API

1. Aller sur [developers.facebook.com](https://developers.facebook.com)
2. Créer une application Meta Business
3. Ajouter le produit WhatsApp
4. Récupérer le token d'accès permanent et le Phone Number ID
5. Configurer le webhook vers `https://votre-domaine.com/webhook`
6. S'abonner aux événements `messages`

### 5. Configurer Google Sheets

1. Créer un projet sur [Google Cloud Console](https://console.cloud.google.com)
2. Activer les APIs Google Sheets et Google Drive
3. Créer un compte de service et télécharger le JSON
4. Encoder en base64 : `base64 -w 0 service-account.json`
5. Mettre la valeur dans `GOOGLE_SHEETS_CREDENTIALS_BASE64`

### 6. Configurer Stripe

1. Créer un compte sur [stripe.com](https://stripe.com)
2. Créer un produit "Budget Bot" avec un prix de 2€/mois récurrent
3. Récupérer la clé secrète, le Price ID, et configurer le webhook
4. URL du webhook Stripe : `https://votre-domaine.com/stripe/webhook`

### 7. Lancer le serveur

```bash
# Développement
uvicorn app.main:app --reload

# Production avec Docker
docker-compose up -d
```

## Commandes du bot

| Commande | Description |
|----------|-------------|
| `/aide` | Afficher l'aide |
| `/bilan` | Résumé des dépenses du mois |
| `/lien` | Lien vers votre Google Sheet |

## Tests

```bash
pytest
```

## Déploiement

```bash
docker-compose up -d
```

Le serveur écoute sur le port 8000. Utilisez un reverse proxy (nginx, Caddy) pour HTTPS.

## Coûts d'exploitation

| Service | Coût estimé |
|---------|------------|
| Whisper | ~0.003€/jour/utilisateur |
| Claude Haiku | ~0.005€/jour/utilisateur |
| WhatsApp | Gratuit (<1000 conv./mois) |
| Google Sheets | Gratuit |
| Hébergement | ~5€/mois |

Seuil de rentabilité : **~5-10 utilisateurs** à 2€/mois.

## Licence

MIT
