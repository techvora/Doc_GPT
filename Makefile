# Any args passed to the make script, use with $(call args, default_value)
args = `arg="$(filter-out $@,$(MAKECMDGOALS))" && echo $${arg:-${1}}`

########################################################################################################################
# Quality checks
########################################################################################################################

test:
	PYTHONPATH=. poetry run pytest tests

test-coverage:
	PYTHONPATH=. poetry run pytest tests --cov smarty_doc --cov-report term --cov-report=html --cov-report xml --junit-xml=tests-results.xml

black:
	poetry run black . --check

ruff:
	poetry run ruff check smarty_doc tests

format:
	poetry run black .
	poetry run ruff check smarty_doc tests --fix

mypy:
	poetry run mypy smarty_doc

check:
	make format
	make mypy

########################################################################################################################
# Run
########################################################################################################################

run:
	poetry run python -m smarty_doc

dev-windows:
	(set PGPT_PROFILES=local & poetry run python -m uvicorn smarty_doc.main:app --reload --port 8001)

dev:
	PYTHONUNBUFFERED=1 PGPT_PROFILES=local poetry run python -m uvicorn smarty_doc.main:app --reload --port 8001

# Mode-specific commands
run-rag:
	cd smarty_doc/modes/rag_mode && poetry run python rag_service.py

run-chat:
	cd smarty_doc/modes/chat_mode && poetry run python chat_service.py

run-search:
	cd smarty_doc/modes/search_mode && poetry run python search_service.py

run-summarize:
	cd smarty_doc/modes/summarize_mode && poetry run python summarize_service.py

########################################################################################################################
# Frontend
########################################################################################################################

frontend-install:
	cd frontend && npm install

frontend-dev:
	cd frontend && npm start

frontend-build:
	./scripts/build_frontend.sh

frontend-clean:
	rm -rf frontend/build
	rm -rf frontend/node_modules

########################################################################################################################
# Modular Architecture
########################################################################################################################

copy-rag:
	@echo "Copying RAG mode to current directory..."
	cp -r smarty_doc/modes/rag_mode/ ./
	cp -r smarty_doc/core/ ./
	@echo "✅ RAG mode copied! Run: cd rag_mode && pip install -r requirements.txt"

copy-chat:
	@echo "Copying Chat mode to current directory..."
	cp -r smarty_doc/modes/chat_mode/ ./
	cp -r smarty_doc/core/ ./
	@echo "✅ Chat mode copied! Run: cd chat_mode && pip install -r requirements.txt"

copy-search:
	@echo "Copying Search mode to current directory..."
	cp -r smarty_doc/modes/search_mode/ ./
	cp -r smarty_doc/core/ ./
	@echo "✅ Search mode copied! Run: cd search_mode && pip install -r requirements.txt"

copy-summarize:
	@echo "Copying Summarize mode to current directory..."
	cp -r smarty_doc/modes/summarize_mode/ ./
	cp -r smarty_doc/core/ ./
	@echo "✅ Summarize mode copied! Run: cd summarize_mode && pip install -r requirements.txt"

setup-local:
	@echo "Setting up local configuration..."
	mkdir -p models/llm models/embedding
	cp config/settings-local.yaml ./
	@echo "✅ Local setup complete! Download models and run your mode."

setup-api:
	@echo "Setting up API configuration..."
	cp config/settings-openai.yaml ./
	@echo "✅ API setup complete! Set OPENAI_API_KEY and run your mode."

download-models:
	@echo "Downloading recommended models..."
	mkdir -p models/llm models/embedding
	@echo "Downloading LLM model..."
	wget -O models/llm/llama-3.1-8b-instruct.gguf \
		"https://huggingface.co/TheBloke/Llama-3.1-8B-Instruct-GGUF/resolve/main/llama-3.1-8b-instruct-q4_k_m.gguf" || echo "❌ LLM download failed"
	@echo "Downloading embedding model..."
	python -c "from sentence_transformers import SentenceTransformer; model = SentenceTransformer('all-MiniLM-L6-v2'); model.save('models/embedding/all-MiniLM-L6-v2'); print('✅ Models downloaded!')" || echo "❌ Embedding download failed"

########################################################################################################################
# Misc
########################################################################################################################

api-docs:
	PGPT_PROFILES=mock poetry run python scripts/extract_openapi.py smarty_doc.main:app --out fern/openapi/openapi.json

ingest:
	@poetry run python scripts/ingest_folder.py $(call args)

stats:
	poetry run python scripts/utils.py stats

wipe:
	poetry run python scripts/utils.py wipe

setup:
	poetry run python scripts/setup

list:
	@echo "Available commands:"
	@echo ""
	@echo "🧪 Quality Checks:"
	@echo "  test            : Run tests using pytest"
	@echo "  test-coverage   : Run tests with coverage report"
	@echo "  black           : Check code format with black"
	@echo "  ruff            : Check code with ruff"
	@echo "  format          : Format code with black and ruff"
	@echo "  mypy            : Run mypy for type checking"
	@echo "  check           : Run format and mypy commands"
	@echo ""
	@echo "🚀 Running Applications:"
	@echo "  run             : Run the main application"
	@echo "  dev-windows     : Run in development mode on Windows"
	@echo "  dev             : Run in development mode"
	@echo "  run-rag         : Run RAG mode"
	@echo "  run-chat        : Run Chat mode"
	@echo "  run-search      : Run Search mode"
	@echo "  run-summarize   : Run Summarize mode"
	@echo ""
	@echo "📦 Copy-Paste Commands:"
	@echo "  copy-rag        : Copy RAG mode to current directory"
	@echo "  copy-chat       : Copy Chat mode to current directory"
	@echo "  copy-search     : Copy Search mode to current directory"
	@echo "  copy-summarize  : Copy Summarize mode to current directory"
	@echo ""
	@echo "⚙️ Setup Commands:"
	@echo "  setup-local     : Setup local configuration"
	@echo "  setup-api        : Setup API configuration"
	@echo "  download-models  : Download recommended models"
	@echo ""
	@echo "🎨 Frontend:"
	@echo "  frontend-install: Install frontend dependencies"
	@echo "  frontend-dev    : Run frontend development server"
	@echo "  frontend-build  : Build frontend for production"
	@echo "  frontend-clean  : Clean frontend build artifacts"
	@echo ""
	@echo "📚 Documentation & Utils:"
	@echo "  api-docs        : Generate API documentation"
	@echo "  ingest          : Ingest data using specified script"
	@echo "  wipe            : Wipe data using specified script"
	@echo "  setup           : Setup the application"
