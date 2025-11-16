# Historical Documents Analysis Platform

Una piattaforma web avanzata per l'analisi di documenti storici utilizzando AI e NLP (Natural Language Processing).

## Caratteristiche Principali

- **Gestione Documenti**: Caricamento, storage e gestione di documenti storici (PDF, TXT, DOC, DOCX)
- **Analisi NLP con AI**: Estrazione automatica di entità, eventi storici e generazione di riassunti tramite Claude API
- **Dashboard Interattiva**: Visualizzazioni statistiche e grafici sui documenti e le entità estratte
- **Timeline Storica**: Vista cronologica degli eventi storici estratti dai documenti
- **Chat AI**: Interfaccia conversazionale per interrogare i documenti in linguaggio naturale
- **Web Scraping**: Moduli per importare documenti da archivi storici (Europeana, Internet Archive)

## Architettura del Sistema

```
┌─────────────────────────────────────────────────────────────┐
│                   Frontend (React + Vite)                    │
│  Dashboard | Documents | Timeline | AI Chat | Authentication│
└─────────────────────────┬───────────────────────────────────┘
                          │ REST API (JSON)
┌─────────────────────────▼───────────────────────────────────┐
│                   Backend (FastAPI)                          │
│  API Routes | Services | NLP Client | Scrapers | Auth       │
└─────────────────────────┬───────────────────────────────────┘
                          │ SQLAlchemy ORM
┌─────────────────────────▼───────────────────────────────────┐
│              Database (PostgreSQL)                           │
│    users | documents | entities | events | relationships    │
└─────────────────────────────────────────────────────────────┘

Integrazione Esterna: Claude API (Anthropic)
```

## Stack Tecnologico

### Backend
- **Python 3.11+**
- **FastAPI**: Framework web ad alte prestazioni
- **SQLAlchemy**: ORM per PostgreSQL
- **Anthropic Claude**: API per NLP e AI
- **BeautifulSoup + Requests**: Web scraping
- **JWT**: Autenticazione
- **Pytest**: Testing

### Frontend
- **React 18**: Libreria UI
- **Vite**: Build tool e dev server
- **React Router**: Routing
- **TanStack Query**: State management e data fetching
- **Recharts**: Visualizzazioni grafiche
- **Axios**: HTTP client

### Database
- **PostgreSQL 15**: Database relazionale principale

### DevOps
- **Docker & Docker Compose**: Containerizzazione
- **Alembic**: Migrazioni database

## Prerequisiti

- **Python 3.11+**
- **Node.js 18+**
- **PostgreSQL 15+**
- **Docker & Docker Compose** (opzionale ma raccomandato)
- **API Key di Anthropic** per l'integrazione Claude

## Installazione e Configurazione

### Opzione 1: Docker Compose (Raccomandato)

1. **Clona il repository**
```bash
git clone <repository-url>
cd historical-doc-platform
```

2. **Configura le variabili d'ambiente**
```bash
# Backend
cp backend/.env.example backend/.env
# Modifica backend/.env e inserisci:
# - ANTHROPIC_API_KEY: la tua chiave API di Claude
# - SECRET_KEY e JWT_SECRET_KEY: chiavi segrete per la sicurezza
```

3. **Avvia l'applicazione**
```bash
docker-compose up -d
```

4. **Accedi all'applicazione**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs (Swagger): http://localhost:8000/docs

### Opzione 2: Installazione Manuale

#### Backend

1. **Crea ambiente virtuale Python**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# oppure
venv\Scripts\activate  # Windows
```

2. **Installa dipendenze**
```bash
pip install -r requirements.txt
```

3. **Configura database PostgreSQL**
```bash
# Crea database
createdb historical_docs

# Configura .env con la stringa di connessione
DATABASE_URL=postgresql://user:password@localhost:5432/historical_docs
```

4. **Configura le variabili d'ambiente**
```bash
cp .env.example .env
# Modifica .env con le tue configurazioni
```

5. **Inizializza il database**
```bash
# Le tabelle vengono create automaticamente all'avvio
# Oppure usa Alembic per le migrazioni:
alembic upgrade head
```

6. **Avvia il server**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend

1. **Installa dipendenze**
```bash
cd frontend
npm install
```

2. **Configura variabili d'ambiente**
```bash
cp .env.example .env
# Modifica VITE_API_URL se necessario
```

3. **Avvia il server di sviluppo**
```bash
npm run dev
```

4. **Accedi all'applicazione**
- Frontend: http://localhost:3000

## Utilizzo

### 1. Registrazione e Login

1. Vai su http://localhost:3000
2. Clicca su "Don't have an account? Register"
3. Crea un account con email, username e password
4. Effettua il login

### 2. Caricamento Documenti

1. Vai alla pagina "Documents"
2. Clicca "Upload Document"
3. Seleziona un file (PDF, TXT, DOC, DOCX)
4. Compila i metadati (titolo, autore, periodo storico, ecc.)
5. Clicca "Upload Document"

### 3. Analisi con AI

1. Apri un documento dalla lista
2. Clicca "Analyze with AI"
3. L'AI estrarrà:
   - **Entità**: persone, luoghi, organizzazioni, date
   - **Eventi storici**: titolo, descrizione, data, luogo
   - **Riassunto**: sintesi del documento

### 4. Esplorazione Dashboard

1. Torna alla Home
2. Visualizza:
   - Statistiche totali (documenti, entità)
   - Grafici per periodo storico
   - Entità più frequenti
   - Documenti recenti

### 5. Chat con AI

1. Vai alla pagina "AI Chat"
2. Fai domande sui documenti, ad esempio:
   - "Quali sono i temi principali nei documenti?"
   - "Chi è Napoleone secondo i documenti?"
   - "Raccontami degli eventi del 1789"

### 6. Web Scraping (CLI)

Per importare documenti da archivi storici:

```bash
cd backend

# Cerca su Internet Archive
python -m scrapers.cli archive_org "French Revolution" --limit 10 --output results.json

# Cerca su Europeana (richiede API key)
python -m scrapers.cli europeana "Italian Renaissance" --limit 10 --api-key YOUR_KEY
```

## API Endpoints

### Autenticazione
- `POST /api/auth/register` - Registrazione utente
- `POST /api/auth/login` - Login
- `GET /api/auth/me` - Info utente corrente

### Documenti
- `GET /api/documents/` - Lista documenti
- `POST /api/documents/` - Crea documento
- `GET /api/documents/{id}` - Dettaglio documento
- `PUT /api/documents/{id}` - Aggiorna documento
- `DELETE /api/documents/{id}` - Elimina documento
- `POST /api/documents/upload` - Upload file
- `POST /api/documents/{id}/analyze` - Analizza con AI
- `GET /api/documents/stats` - Statistiche

### Entità
- `GET /api/entities/` - Lista entità
- `GET /api/entities/search?query=...` - Cerca entità
- `GET /api/entities/stats` - Statistiche entità

### Chat
- `POST /api/chat/` - Invia domanda all'AI
- `GET /api/chat/timeline` - Timeline eventi storici

Documentazione completa: http://localhost:8000/docs

## Testing

### Backend

```bash
cd backend

# Esegui tutti i test
pytest

# Test con coverage
pytest --cov=app --cov-report=html

# Test specifici
pytest tests/test_documents.py
pytest tests/test_nlp.py -v
```

### Frontend

```bash
cd frontend

# Lint
npm run lint
```

## Struttura del Progetto

```
historical-doc-platform/
├── backend/
│   ├── app/
│   │   ├── api/           # API endpoints
│   │   ├── models/        # Database models (SQLAlchemy)
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── services/      # Business logic
│   │   ├── nlp/           # Claude API integration
│   │   ├── utils/         # Utilities (auth, ecc.)
│   │   ├── config.py      # Configuration
│   │   ├── database.py    # DB setup
│   │   └── main.py        # FastAPI app
│   ├── scrapers/          # Web scraping modules
│   ├── tests/             # Unit tests
│   ├── alembic/           # DB migrations
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── pages/         # Page components
│   │   ├── services/      # API client
│   │   ├── App.jsx        # Main app
│   │   └── main.jsx       # Entry point
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## Schema Database

### Tabelle Principali

**users**
- id, email, username, hashed_password, is_active, is_admin, created_at

**documents**
- id, title, content, summary, file_path, source, author, historical_date, upload_date, language, metadata, owner_id

**entities**
- id, name, entity_type (person|location|organization|date|event|artifact), context, confidence, document_id

**events**
- id, title, description, date, location, participants, significance, event_type, document_id

**relationships**
- id, entity_from_id, entity_to_id, relationship_type, description

## Configurazione Avanzata

### Rate Limiting Claude API

Nel file `.env`:
```
API_RATE_LIMIT=100  # richieste per minuto
```

### Dimensione File Upload

```
MAX_FILE_SIZE=10485760  # 10MB in bytes
```

### CORS Origins

```
CORS_ORIGINS=http://localhost:3000,http://localhost:5173,https://yourdomain.com
```

## Troubleshooting

### Errore "Database connection failed"
- Verifica che PostgreSQL sia in esecuzione
- Controlla DATABASE_URL in `.env`
- Se usi Docker, verifica con `docker-compose logs postgres`

### Errore "Claude API authentication failed"
- Verifica ANTHROPIC_API_KEY in `.env`
- Controlla la validità della chiave su https://console.anthropic.com

### Frontend non si connette al backend
- Verifica che il backend sia in esecuzione su porta 8000
- Controlla VITE_API_URL in frontend/.env
- Verifica le impostazioni CORS nel backend

### Test falliscono
```bash
# Pulisci il database di test
rm backend/test.db

# Reinstalla dipendenze
pip install -r backend/requirements.txt
```

## Contribuire

Questo è un progetto dimostrativo. Per miglioramenti:

1. Fork del repository
2. Crea un branch per la feature (`git checkout -b feature/AmazingFeature`)
3. Commit delle modifiche (`git commit -m 'Add AmazingFeature'`)
4. Push al branch (`git push origin feature/AmazingFeature`)
5. Apri una Pull Request

## Sicurezza

- **NON committare** chiavi API o secrets nel repository
- Usa sempre `.env` per le configurazioni sensibili
- Cambia `SECRET_KEY` e `JWT_SECRET_KEY` in produzione
- Abilita HTTPS in produzione
- Implementa rate limiting per prevenire abusi

## Licenza

Questo progetto è fornito come esempio educativo.

## Contatti e Supporto

Per domande o supporto:
- Apri un issue su GitHub
- Consulta la documentazione API: http://localhost:8000/docs

## Roadmap Futura

- [ ] Supporto OCR per documenti scansionati
- [ ] Export dati in vari formati (JSON, CSV, PDF)
- [ ] Visualizzazione avanzata con grafi di relazioni
- [ ] Ricerca full-text avanzata
- [ ] Supporto multilingua completo
- [ ] Integrazione con più archivi storici
- [ ] API per ricerche semantiche con embeddings
- [ ] Dashboard admin per gestione utenti

---

**Sviluppato con Python, FastAPI, React e Claude AI**
