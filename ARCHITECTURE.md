# Architettura della Piattaforma

## Panoramica

La Historical Documents Analysis Platform è una applicazione full-stack moderna progettata per l'analisi avanzata di documenti storici utilizzando intelligenza artificiale e NLP.

## Principi Architetturali

### 1. Separazione delle Responsabilità (Separation of Concerns)

L'applicazione è divisa in layer distinti:

- **Presentation Layer** (Frontend React): UI e interazione utente
- **API Layer** (FastAPI Routes): Gestione delle richieste HTTP
- **Business Logic Layer** (Services): Logica applicativa
- **Data Access Layer** (Models + ORM): Accesso ai dati
- **External Integration Layer** (NLP Client, Scrapers): Integrazioni esterne

### 2. Architettura a Microservizi Modulari

Sebbene sia un monolite, il codice è organizzato in moduli indipendenti:

- Modulo Documenti
- Modulo Entità
- Modulo Analisi NLP
- Modulo Scraping
- Modulo Autenticazione
- Modulo Chat

Ogni modulo può essere estratto in un microservizio separato se necessario.

### 3. API-First Design

Il backend espone una REST API completa che:
- È indipendente dal frontend
- È documentata automaticamente (OpenAPI/Swagger)
- Può essere consumata da qualsiasi client

## Componenti Principali

### Backend (FastAPI)

#### 1. API Routes (`app/api/`)

Gestiscono le richieste HTTP e delegano la logica ai servizi.

**Pattern utilizzato**: Controller Pattern

```python
@router.post("/documents/", response_model=DocumentSchema)
def create_document(
    document_data: DocumentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    service = DocumentService(db)
    return service.create_document(document_data, current_user.id)
```

#### 2. Services (`app/services/`)

Contengono la business logic.

**Pattern utilizzato**: Service Layer Pattern

Responsabilità:
- Orchestrazione delle operazioni
- Validazione business rules
- Coordinamento tra diversi componenti

#### 3. Models (`app/models/`)

Definiscono lo schema del database.

**Pattern utilizzato**: Active Record (via SQLAlchemy ORM)

Relazioni:
- User → Documents (1:N)
- Document → Entities (1:N)
- Document → Events (1:N)
- Entity → Entity (N:N via Relationships)

#### 4. Schemas (`app/schemas/`)

Validazione e serializzazione dati con Pydantic.

**Pattern utilizzato**: DTO (Data Transfer Object)

Separazione tra:
- Schema di input (`DocumentCreate`)
- Schema di output (`Document`)
- Schema di aggiornamento (`DocumentUpdate`)

#### 5. NLP Integration (`app/nlp/`)

Integrazione con Claude API per analisi NLP.

**Pattern utilizzato**: Client Pattern + Retry Pattern

Funzionalità:
- Estrazione entità (NER)
- Generazione riassunti
- Estrazione eventi
- Q&A conversazionale

**Gestione errori**: Retry con backoff esponenziale (tenacity)

#### 6. Scrapers (`scrapers/`)

Moduli per web scraping di archivi storici.

**Pattern utilizzato**: Strategy Pattern + Template Method

Architettura:
```
BaseScraper (Abstract)
    ├── EuropeanaScraper
    └── ArchiveOrgScraper
```

Ogni scraper implementa:
- `scrape_search_results()`
- `scrape_document_details()`
- `normalize_document()`

### Frontend (React)

#### 1. Component Architecture

**Pattern utilizzato**: Component-Based Architecture

Organizzazione:
```
src/
├── components/     # Componenti riusabili
│   ├── Navbar
│   ├── Dashboard
│   └── DocumentUpload
├── pages/          # Componenti pagina
│   ├── HomePage
│   ├── DocumentsPage
│   └── ChatPage
└── services/       # Integrazione API
    └── api.js
```

#### 2. State Management

**Libreria**: TanStack Query (React Query)

Vantaggi:
- Caching automatico
- Invalidazione intelligente
- Gestione loading/error states
- Ottimizzazione performance

```javascript
const { data, isLoading } = useQuery({
  queryKey: ['documents'],
  queryFn: () => documentsAPI.getAll(),
})
```

#### 3. Routing

**Libreria**: React Router v6

Pattern:
- Route protette con authentication check
- Lazy loading delle pagine (possibile estensione)

#### 4. API Communication

**Libreria**: Axios

Pattern:
- Interceptors per autenticazione
- Gestione errori centralizzata
- Istanza configurata con baseURL

### Database (PostgreSQL)

#### Schema Design

**Normalizzazione**: 3NF (Third Normal Form)

**Indici**:
- Primary keys (automatici)
- Foreign keys (automatici)
- `documents.title` (ricerca)
- `entities.name` (ricerca)
- `entities.entity_type` (filtro)
- `events.date` (ordinamento)

**Constraints**:
- NOT NULL per campi obbligatori
- CASCADE DELETE per relazioni dipendenti

## Flussi Principali

### 1. Upload e Analisi Documento

```
User → Frontend → Backend API
                    ↓
              DocumentService
                    ↓
         [Save to DB + File]
                    ↓
              AnalysisService
                    ↓
              ClaudeClient (API)
                    ↓
        [Extract Entities/Events]
                    ↓
         [Save to DB]
                    ↓
              Return Results
```

### 2. Chat Q&A

```
User Question → Frontend → Backend API
                             ↓
                       ChatService
                             ↓
                [Retrieve Relevant Docs]
                             ↓
                    [Build Context]
                             ↓
                   ClaudeClient (API)
                             ↓
                    [Generate Answer]
                             ↓
                    Return + Sources
```

### 3. Web Scraping

```
CLI Command → Scraper
                ↓
        [Fetch from Archive]
                ↓
        [Parse HTML/JSON]
                ↓
        [Normalize Data]
                ↓
        [Save to JSON/DB]
```

## Sicurezza

### 1. Autenticazione

**Meccanismo**: JWT (JSON Web Tokens)

Flow:
1. Login → Username/Password
2. Verifica credenziali
3. Genera JWT token
4. Client salva token (localStorage)
5. Ogni richiesta include token in header `Authorization: Bearer <token>`

### 2. Autorizzazione

**Pattern**: Dependency Injection

```python
current_user: User = Depends(get_current_active_user)
```

Ogni endpoint protetto richiede autenticazione.

### 3. Password Hashing

**Algoritmo**: Bcrypt

```python
from passlib.context import CryptContext
pwd_context = CryptContext(schemes=["bcrypt"])
```

### 4. CORS

Configurato per permettere richieste solo da origini autorizzate:

```python
allow_origins=settings.cors_origins_list
```

### 5. Input Validation

**Pydantic**: Validazione automatica di tutti gli input API

- Type checking
- Constraints (min/max length, regex patterns)
- Sanitizzazione automatica

## Scalabilità

### Strategie Implementate

1. **Database Connection Pooling**: SQLAlchemy pool
2. **API Response Caching**: React Query sul frontend
3. **Pagination**: Tutti gli endpoint lista supportano skip/limit
4. **Async Operations**: FastAPI async/await per I/O

### Possibili Estensioni

1. **Redis Caching**: Cache per query frequenti
2. **Task Queue**: Celery per analisi AI asincrone
3. **Load Balancing**: Multiple backend instances
4. **CDN**: Serve static assets
5. **Database Read Replicas**: Separare read/write
6. **Microservices**: Estrarre NLP service separato

## Testing

### Backend Testing Strategy

**Framework**: Pytest

**Tipologie**:
1. **Unit Tests**: Testano singole funzioni/classi
2. **Integration Tests**: Testano interazione tra componenti
3. **API Tests**: Testano endpoints con TestClient

**Mocking**:
- Database: SQLite in-memory
- Claude API: AsyncMock

**Coverage Target**: >80%

### Frontend Testing Strategy

**Strumenti potenziali**:
- Jest + React Testing Library
- Cypress (E2E)

## Monitoring e Logging

### Logging

**Backend**: Python `logging` module

Livelli:
- DEBUG: Dettagli sviluppo
- INFO: Operazioni normali
- WARNING: Situazioni anomale
- ERROR: Errori gestiti

### Error Handling

**Pattern**: Centralizzato con exception handlers

```python
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(status_code=404, content={"detail": "Not found"})
```

## Performance

### Ottimizzazioni Implementate

1. **Lazy Loading**: Relazioni DB caricate on-demand
2. **Connection Pooling**: Riuso connessioni DB
3. **HTTP/2**: Vite dev server
4. **Code Splitting**: Possibile con React + Vite
5. **Image Optimization**: (da implementare per uploads)

### Bottleneck Potenziali

1. **Claude API**: Rate limiting (gestito con retry)
2. **PDF Processing**: CPU-intensive (possibile queue)
3. **Database Queries**: Ottimizzare con indici
4. **File Uploads**: Limitare dimensione, validare tipo

## Deployment

### Development

```bash
docker-compose up
```

Servizi:
- Frontend: localhost:3000
- Backend: localhost:8000
- PostgreSQL: localhost:5432

### Production (Suggerito)

**Frontend**:
- Build: `npm run build`
- Host: Nginx, Netlify, Vercel

**Backend**:
- Server: Gunicorn/Uvicorn workers
- Reverse Proxy: Nginx
- Container: Docker
- Orchestration: Kubernetes/Docker Swarm

**Database**:
- Managed PostgreSQL (AWS RDS, DigitalOcean)
- Backup automatici
- Read replicas per scaling

**Monitoring**:
- Sentry (error tracking)
- Prometheus + Grafana (metrics)
- ELK Stack (logging)

## Estensibilità

### Punti di Estensione

1. **Nuovi Scrapers**: Estendere `BaseScraper`
2. **Nuovi Entity Types**: Aggiungere a `EntityType` enum
3. **Nuovi Endpoints**: Creare nuovi router
4. **Nuove Analisi NLP**: Estendere `ClaudeClient`
5. **Nuove Visualizzazioni**: Aggiungere componenti React

### Plugin Architecture (Futura)

Possibile implementare sistema di plugin per:
- Custom analyzers
- Export formats
- External integrations

## Conclusione

L'architettura è progettata per essere:
- **Modulare**: Componenti indipendenti
- **Testabile**: Dependency injection, mocking
- **Scalabile**: Design patterns appropriati
- **Manutenibile**: Codice pulito, documentato
- **Estendibile**: Nuove features facilmente integrabili
