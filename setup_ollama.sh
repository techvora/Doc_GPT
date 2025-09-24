#!/bin/bash
# Setup script for Ollama with better models for PrivateGPT

echo "Setting up Ollama for better conversational responses..."

# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Start Ollama service
ollama serve &

# Wait for service to start
sleep 5

# Pull better models for RAG
echo "Downloading better models for conversational RAG..."

# Llama 3.1 70B for much better responses (if you have enough RAM)
# ollama pull llama3.1:70b

# Llama 3.1 8B Instruct (better than the GGUF version)
ollama pull llama3.1:8b-instruct

# Alternative: Mistral 7B Instruct (excellent for RAG)
ollama pull mistral:7b-instruct

# Alternative: CodeLlama for technical documents
ollama pull codellama:7b-instruct

echo "Ollama setup complete!"
echo "To use Ollama with PrivateGPT, run:"
echo "PGPT_PROFILES=ollama python3 -m private_gpt"
