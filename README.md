# HCLTech Knowledge Navigator Agent

An enterprise AI copilot that unifies organizational knowledge across SharePoint, Teams, and documents into a single conversational interface.

## 🏗️ Project Structure

```
hcltech-knowledge-navigator/
├── backend/                    # Python FastAPI backend
│   ├── app/                   # Main application package
│   │   ├── __init__.py
│   │   ├── main.py           # FastAPI application
│   │   ├── config.py         # Configuration management
│   │   ├── models/           # Pydantic models & schemas
│   │   ├── agents/           # AI agents (query, retrieval, task)
│   │   ├── connectors/       # External service connectors
│   │   ├── services/         # Business logic services
│   │   └── utils/            # Utility functions
│   ├── tests/                # Test suite
│   ├── requirements.txt      # Python dependencies
│   └── setup_azure.sh       # Azure setup script
├── frontend/                  # React frontend
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── pages/           # Page components
│   │   └── App.jsx          # Main React app
│   └── public/              # Static assets
├── docs/                     # Documentation
├── docker/                   # Docker configurations
└── scripts/                  # Utility scripts
```

## 🚀 Quick Start

1. **Setup Backend:**
   ```bash
   cd backend
   python -m venv venv
   venv\Scripts\activate  # Windows
   pip install -r requirements.txt
   ```

2. **Configure Environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your Azure credentials
   ```

3. **Run Tests:**
   ```bash
   python -m pytest backend/tests/
   ```

4. **Start API Server:**
   ```bash
   python backend/app/main.py
   ```

5. **Setup Frontend:**
   ```bash
   cd frontend
   npm install
   npm start
   ```

## 📚 Documentation

- [Architecture Guide](docs/ARCHITECTURE_GUIDE.md)
- [Deployment Guide](docs/DEPLOYMENT_GUIDE.md)
- [API Documentation](docs/API_DOCUMENTATION.md)
- [Quick Reference](docs/QUICK_REFERENCE.md)

## 🛠️ Features

- **Conversational RAG**: Hybrid search with semantic reranking
- **Multi-Step Reasoning**: Azure AI Foundry pattern for complex queries
- **Multi-Agent System**: Intent classification and task automation
- **Contextual Actions**: Open files, send summaries, route tasks
- **Enterprise Integration**: Azure OpenAI, AI Search, SharePoint
- **Automated Data Sync**: Scheduled indexing from SharePoint and other sources
- **Document Processing**: PDF, Word, PowerPoint support
- **Session Management**: Conversation memory and context
- **Source Citations**: All answers include document references
- **Microsoft Copilot Studio**: Deploy as M365 Copilot extension

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests: `python -m pytest backend/tests/`
5. Submit a pull request

## 📄 License

This project is proprietary to HCLTech.