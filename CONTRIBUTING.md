# Guida per Contribuire

Grazie per l'interesse a contribuire al progetto Historical Documents Analysis Platform!

## Come Contribuire

### 1. Segnalazione Bug

Apri un issue su GitHub con:
- Descrizione chiara del problema
- Passi per riprodurlo
- Comportamento atteso vs comportamento attuale
- Screenshot se applicabile
- Versione del software e ambiente (OS, browser, Python version)

### 2. Richiesta di Nuove Funzionalità

Apri un issue con:
- Descrizione della funzionalità
- Caso d'uso
- Possibile implementazione (se hai idee)

### 3. Pull Request

#### Setup Ambiente di Sviluppo

```bash
# Fork e clone
git clone https://github.com/YOUR_USERNAME/historical-doc-platform.git
cd historical-doc-platform

# Setup backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Setup frontend
cd ../frontend
npm install
```

#### Workflow

1. Crea un branch per la tua feature
```bash
git checkout -b feature/nome-feature
```

2. Fai le modifiche
3. Scrivi test per il nuovo codice
4. Assicurati che tutti i test passino
```bash
# Backend
cd backend
pytest

# Frontend
cd frontend
npm run lint
```

5. Commit con messaggi descrittivi
```bash
git commit -m "Add: descrizione feature"
```

6. Push e crea Pull Request
```bash
git push origin feature/nome-feature
```

## Coding Standards

### Backend (Python)

- **PEP 8**: Segui le convenzioni Python
- **Type Hints**: Usa type hints dove possibile
- **Docstrings**: Documenta funzioni e classi
```python
def extract_entities(text: str) -> List[Dict]:
    """
    Extract named entities from text.

    Args:
        text: Input text to analyze

    Returns:
        List of entity dictionaries
    """
```

### Frontend (JavaScript)

- **ESLint**: Esegui `npm run lint`
- **Naming**: camelCase per variabili, PascalCase per componenti
- **Components**: Preferisci functional components con hooks

### Git Commit Messages

```
Add: nuova funzionalità
Fix: correzione bug
Update: modifica esistente
Refactor: ristrutturazione codice
Docs: documentazione
Test: aggiunta test
```

## Testing

### Backend

```bash
cd backend
pytest -v
pytest --cov=app
```

Obiettivo coverage: >80%

### Frontend

Implementa test con React Testing Library per nuovi componenti.

## Documentazione

- Aggiorna README.md se cambi funzionalità principali
- Aggiorna ARCHITECTURE.md se modifichi l'architettura
- Commenta codice complesso

## Code Review

Le PR saranno revisionate per:
- Qualità del codice
- Test coverage
- Documentazione
- Conformità agli standard

## Licenza

Contribuendo, accetti che il tuo codice sia rilasciato sotto la stessa licenza del progetto.
