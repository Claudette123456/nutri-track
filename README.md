# NutriTrack

Application PWA de tracking nutritionnel par analyse d'images.

## Fonctionnalités

- 📸 **Analyse par photo** : Prends en photo ton repas, l'AI calcule calories & protéines
- 📊 **Stats complètes** : Quotidien, hebdomadaire, mensuel, annuel
- 📱 **PWA** : Installable sur téléphone, fonctionne offline
- 🔒 **Local first** : Données stockées localement (SQLite)

## Architecture

```
nutri-track/
├── backend/          # FastAPI + SQLite
├── frontend/         # React + Vite + PWA
└── docker-compose.yml
```

## Démarrage rapide

```bash
docker-compose up -d
```

- Frontend : http://localhost:3000
- Backend API : http://localhost:8000

## Développement

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Configuration

Créer un fichier `.env` dans `backend/` :
```
OPENAI_API_KEY=sk-...
```

## License

MIT
