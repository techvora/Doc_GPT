#!/bin/bash
# Universal SmartyDoc Runner
# Usage: ./run_smartydoc.sh [profile]

# Default profile
PROFILE=${1:-openai}

echo "🚀 Starting SmartyDoc with profile: $PROFILE"
echo "📍 Available profiles: openai, gemini, azopenai, sagemaker, local, ollama"
echo ""

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found. Please run: python3 -m venv .venv"
    exit 1
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source .venv/bin/activate

# Check if profile configuration exists
if [ ! -f "settings-${PROFILE}.yaml" ]; then
    echo "❌ Profile configuration not found: settings-${PROFILE}.yaml"
    echo "📋 Available profiles:"
    ls settings-*.yaml | sed 's/settings-//g' | sed 's/.yaml//g' | sed 's/^/  - /g'
    exit 1
fi

# Check for required environment variables based on profile
case $PROFILE in
    "openai")
        if [ -z "$OPENAI_API_KEY" ]; then
            echo "⚠️  OPENAI_API_KEY not set. Please set it:"
            echo "   export OPENAI_API_KEY=\"sk-your-key-here\""
            echo ""
            echo "💡 You can also create a .env file with:"
            echo "   OPENAI_API_KEY=sk-your-key-here"
        fi
        ;;
    "gemini")
        if [ -z "$GOOGLE_API_KEY" ]; then
            echo "⚠️  GOOGLE_API_KEY not set. Please set it:"
            echo "   export GOOGLE_API_KEY=\"your-key-here\""
            echo ""
            echo "💡 You can also create a .env file with:"
            echo "   GOOGLE_API_KEY=your-key-here"
        fi
        ;;
    "azopenai")
        if [ -z "$AZ_OPENAI_API_KEY" ]; then
            echo "⚠️  AZ_OPENAI_API_KEY not set. Please set it:"
            echo "   export AZ_OPENAI_API_KEY=\"your-key-here\""
            echo "   export AZ_OPENAI_ENDPOINT=\"https://your-resource.openai.azure.com/\""
            echo "   export AZ_OPENAI_LLM_DEPLOYMENT_NAME=\"your-llm-deployment\""
            echo "   export AZ_OPENAI_EMBEDDING_DEPLOYMENT_NAME=\"your-embedding-deployment\""
        fi
        ;;
    "sagemaker")
        if [ -z "$SAGEMAKER_LLM_ENDPOINT" ]; then
            echo "⚠️  SAGEMAKER_LLM_ENDPOINT not set. Please set it:"
            echo "   export SAGEMAKER_LLM_ENDPOINT=\"your-llm-endpoint\""
            echo "   export SAGEMAKER_EMBEDDING_ENDPOINT=\"your-embedding-endpoint\""
            echo "   export AWS_DEFAULT_REGION=\"us-east-1\""
        fi
        ;;
esac

echo "🌐 Starting SmartyDoc..."
echo "📱 Access at: http://localhost:8001"
echo "🛑 Press Ctrl+C to stop"
echo ""

# Run SmartyDoc with specified profile
PGPT_PROFILES=$PROFILE python3 -m smarty_doc
