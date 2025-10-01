# React UI Setup Guide

This guide will help you set up and run SmartyDoc with the new React-based UI.

## Prerequisites

### Backend Requirements
- Python 3.11+
- Poetry (for dependency management)
- Node.js 18+ (for frontend development)
- npm or yarn

### System Requirements
- At least 8GB RAM (for running LLMs)
- 10GB+ free disk space (for models and data)

## Quick Start

### 1. Backend Setup

```bash
# Clone the repository (if not already done)
git clone <repository-url>
cd smarty-doc

# Install Python dependencies
poetry install --extras ui

# Install frontend dependencies
make frontend-install

# Build the frontend
make frontend-build

# Run the application
make dev
```

### 2. Access the UI

Once the backend is running, you can access the React UI at:
- **Production**: `http://localhost:8001/` (served by FastAPI)
- **Development**: `http://localhost:3000/` (React dev server)

## Development Mode

For frontend development with hot reloading:

### Terminal 1: Backend
```bash
# Activate virtual environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Run backend
make dev
```

### Terminal 2: Frontend
```bash
# Run frontend development server
make frontend-dev
```

## Features

### 🎨 Modern UI Components
- **Chat Interface**: Real-time chat with streaming responses
- **File Manager**: Upload, manage, and delete documents
- **Mode Selector**: Switch between RAG, Search, Basic Chat, and Summarize modes
- **Settings Panel**: View system status and configuration

### 🔄 Real-time Communication
- **WebSocket Support**: Live chat streaming
- **REST API**: File operations and settings
- **Error Handling**: Graceful error states and retry logic

### 📱 Responsive Design
- **Mobile-friendly**: Works on all screen sizes
- **Dark/Light Theme**: Automatic theme detection
- **Accessibility**: WCAG compliant components

## Configuration

### Environment Variables

Create a `.env` file in the frontend directory:

```env
# API Configuration
REACT_APP_API_URL=http://localhost:8001
REACT_APP_WS_URL=ws://localhost:8001/ws

# Optional: Custom branding
REACT_APP_APP_NAME=SmartyDoc
REACT_APP_APP_VERSION=1.0.0
```

### Backend Configuration

The UI settings are configured in your settings file (e.g., `settings.yaml`):

```yaml
ui:
  enabled: true
  path: "/"
  default_mode: "RAG"
  default_chat_system_prompt: "You are a helpful AI assistant."
  default_query_system_prompt: "You are a helpful AI assistant that answers questions based on provided context."
  default_summarization_system_prompt: "You are a helpful AI assistant that creates summaries."
  delete_file_button_enabled: true
  delete_all_files_button_enabled: false
```

## API Endpoints

The React UI uses the following API endpoints:

### REST API
- `GET /v1/ui/files` - Get list of ingested files
- `POST /v1/ui/upload` - Upload files
- `DELETE /v1/ui/files/{file_name}` - Delete specific file
- `DELETE /v1/ui/files` - Delete all files
- `GET /v1/ui/settings` - Get current settings

### WebSocket
- `WS /ws` - Real-time chat communication

## Troubleshooting

### Common Issues

#### 1. Frontend Build Fails
```bash
# Clean and reinstall dependencies
make frontend-clean
make frontend-install
make frontend-build
```

#### 2. WebSocket Connection Issues
- Ensure the backend is running on port 8001
- Check firewall settings
- Verify WebSocket URL in frontend configuration

#### 3. File Upload Issues
- Check file size limits
- Ensure supported file types (.pdf, .txt, .docx, .md)
- Verify backend storage permissions

#### 4. Chat Not Working
- Check WebSocket connection status (indicator in UI)
- Verify LLM configuration in settings
- Check backend logs for errors

### Debug Mode

Enable debug logging:

```bash
# Backend
PYTHONUNBUFFERED=1 PGPT_PROFILES=local poetry run python -m uvicorn smarty_doc.main:app --reload --port 8001 --log-level debug

# Frontend
REACT_APP_DEBUG=true npm start
```

## Production Deployment

### 1. Build Frontend
```bash
make frontend-build
```

### 2. Configure Production Settings
Update your production settings file with appropriate values for:
- Database configuration
- Model paths
- Security settings
- CORS configuration

### 3. Run with Production Server
```bash
# Using Gunicorn (recommended)
poetry run gunicorn smarty_doc.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8001

# Or using Uvicorn directly
poetry run uvicorn smarty_doc.main:app --host 0.0.0.0 --port 8001
```

## Customization

### Styling
- Modify `frontend/src/index.css` for global styles
- Update `frontend/tailwind.config.js` for theme customization
- Edit component-specific styles in individual `.tsx` files

### Components
- Add new components in `frontend/src/components/`
- Create custom hooks in `frontend/src/hooks/`
- Update API integration in `frontend/src/hooks/useApi.ts`

### Backend Integration
- Add new API endpoints in `smarty_doc/server/ui/ui_router.py`
- Extend WebSocket functionality in `smarty_doc/ui/react_ui.py`
- Update settings schema in `smarty_doc/settings/settings.py`

## Contributing

1. Follow the existing code style and patterns
2. Use TypeScript for all frontend code
3. Add proper error handling and loading states
4. Test your changes in both development and production modes
5. Update documentation as needed

## Support

For issues and questions:
- Check the [main documentation](https://docs.smartydoc.dev/)
- Open an issue on GitHub
- Join the [Discord community](https://discord.gg/bK6mRVpErU)

