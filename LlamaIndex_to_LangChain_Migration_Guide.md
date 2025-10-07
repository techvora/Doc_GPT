# LlamaIndex to LangChain Migration Guide

## 📋 Executive Summary

Both **PrivateGPT** and **SmartyDoc** are currently built on **LlamaIndex**, but switching to **LangChain** is definitely possible. However, the complexity and amount of changes required varies significantly between the two frameworks due to their different architectural approaches.

---

## 🎯 **Migration Complexity Overview**

| Framework | Migration Complexity | Changes Required | Time Estimate |
|-----------|---------------------|------------------|---------------|
| **PrivateGPT** | 🔴 **High** | Extensive refactoring | 2-4 weeks |
| **SmartyDoc** | 🟡 **Medium** | Moderate refactoring | 1-2 weeks |

---

## 🏗️ **PrivateGPT: LlamaIndex to LangChain Migration**

### **Current LlamaIndex Dependencies**
```toml
# Current PrivateGPT dependencies
llama-index-core = ">=0.11.2,<0.12.0"
llama-index-readers-file = "*"
llama-index-llms-llama-cpp = "*"
llama-index-llms-openai = "*"
llama-index-llms-ollama = "*"
llama-index-embeddings-huggingface = "*"
llama-index-embeddings-openai = "*"
llama-index-vector-stores-qdrant = "*"
llama-index-vector-stores-chroma = "*"
```

### **Required Changes for PrivateGPT**

#### **1. Core Architecture Changes** 🔴 **High Impact**
```python
# Current LlamaIndex approach
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader
from llama_index.core.llms import LLM
from llama_index.core.embeddings import BaseEmbedding

# New LangChain approach
from langchain.vectorstores import VectorStore
from langchain.llms import BaseLLM
from langchain.embeddings import Embeddings
from langchain.document_loaders import DirectoryLoader
```

#### **2. Component Refactoring** 🔴 **High Impact**
```python
# Current: LlamaIndex Components
class LLMComponent:
    def __init__(self, settings: Settings) -> None:
        match settings.llm.mode:
            case "llamacpp":
                from llama_index.llms.llama_cpp import LlamaCPP
                self.llm = LlamaCPP(...)
            case "openai":
                from llama_index.llms.openai import OpenAI
                self.llm = OpenAI(...)

# New: LangChain Components
class LLMComponent:
    def __init__(self, settings: Settings) -> None:
        match settings.llm.mode:
            case "llamacpp":
                from langchain.llms import LlamaCpp
                self.llm = LlamaCpp(...)
            case "openai":
                from langchain.llms import OpenAI
                self.llm = OpenAI(...)
```

#### **3. RAG Pipeline Changes** 🔴 **High Impact**
```python
# Current: LlamaIndex RAG
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader
from llama_index.core.query_engine import RetrieverQueryEngine

# Load documents
documents = SimpleDirectoryReader('data').load_data()
index = VectorStoreIndex.from_documents(documents)
query_engine = index.as_query_engine()

# New: LangChain RAG
from langchain.document_loaders import DirectoryLoader
from langchain.vectorstores import Chroma
from langchain.chains import RetrievalQA

# Load documents
loader = DirectoryLoader('data')
documents = loader.load()
vectorstore = Chroma.from_documents(documents, embeddings)
qa_chain = RetrievalQA.from_chain_type(llm, retriever=vectorstore.as_retriever())
```

#### **4. API Endpoint Changes** 🟡 **Medium Impact**
```python
# Current: LlamaIndex-based endpoints
@router.post("/v1/chat/completions")
async def chat_completions(request: ChatCompletionRequest):
    # LlamaIndex query engine
    response = query_engine.query(request.messages[-1].content)
    return ChatCompletionResponse(choices=[...])

# New: LangChain-based endpoints
@router.post("/v1/chat/completions")
async def chat_completions(request: ChatCompletionRequest):
    # LangChain QA chain
    response = qa_chain.run(request.messages[-1].content)
    return ChatCompletionResponse(choices=[...])
```

### **PrivateGPT Migration Steps**

1. **Update Dependencies** (1-2 days)
   ```bash
   # Remove LlamaIndex
   poetry remove llama-index-core llama-index-readers-file
   
   # Add LangChain
   poetry add langchain langchain-community langchain-openai
   ```

2. **Refactor Core Components** (1-2 weeks)
   - Replace all LlamaIndex imports with LangChain equivalents
   - Update component initialization logic
   - Modify RAG pipeline implementation

3. **Update API Endpoints** (3-5 days)
   - Modify chat completions endpoint
   - Update embedding generation endpoint
   - Adjust document ingestion logic

4. **Testing & Validation** (3-5 days)
   - Test all API endpoints
   - Validate RAG functionality
   - Performance testing

---

## 🏗️ **SmartyDoc: LlamaIndex to LangChain Migration**

### **Current LlamaIndex Dependencies**
```toml
# Current SmartyDoc dependencies
llama-index-core = ">=0.11.2,<0.12.0"
llama-index-llms-llama-cpp = {version = "*", optional = true}
llama-index-llms-openai = {version ="*", optional = true}
llama-index-llms-ollama = {version ="*", optional = true}
llama-index-embeddings-huggingface = {version ="*", optional = true}
llama-index-embeddings-openai = {version ="*", optional = true}
llama-index-vector-stores-qdrant = {version ="*", optional = true}
llama-index-vector-stores-chroma = {version ="*", optional = true}
```

### **Required Changes for SmartyDoc**

#### **1. Core Service Abstraction** 🟡 **Medium Impact**
```python
# Current: LlamaIndex-based services
class LLMService(BaseService):
    def _setup_llm_component(self):
        # LlamaIndex component setup
        pass

# New: LangChain-based services
class LLMService(BaseService):
    def _setup_llm_component(self):
        # LangChain component setup
        pass
```

#### **2. Universal Model Loader** 🟡 **Medium Impact**
```python
# Current: LlamaIndex CustomLLM
class UniversalModelLoader(CustomLLM):
    def complete(self, prompt: str) -> CompletionResponse:
        # LlamaIndex completion logic
        pass

# New: LangChain BaseLLM
class UniversalModelLoader(BaseLLM):
    def _call(self, prompt: str, stop=None) -> str:
        # LangChain completion logic
        pass
```

#### **3. Mode-Specific Changes** 🟢 **Low Impact**
```python
# RAG Mode - Minimal changes due to abstraction
class RAGService:
    def __init__(self, config_path: str):
        self.llm_service = LLMService(config_path)  # Same interface
        self.embedding_service = EmbeddingService(config_path)  # Same interface
        self.vector_store_service = VectorStoreService(config_path)  # Same interface
```

### **SmartyDoc Migration Steps**

1. **Update Dependencies** (1 day)
   ```bash
   # Remove LlamaIndex
   poetry remove llama-index-core
   
   # Add LangChain
   poetry add langchain langchain-community langchain-openai
   ```

2. **Refactor Core Services** (3-5 days)
   - Update `LLMService` to use LangChain
   - Modify `EmbeddingService` for LangChain
   - Update `VectorStoreService` for LangChain

3. **Update Universal Model Loader** (2-3 days)
   - Convert from LlamaIndex `CustomLLM` to LangChain `BaseLLM`
   - Maintain same interface for backward compatibility

4. **Mode Testing** (2-3 days)
   - Test all modes (RAG, Chat, Search, Summarize)
   - Validate configuration switching
   - Ensure zero code changes still work

---

## 🔄 **Migration Benefits & Trade-offs**

### **Benefits of Switching to LangChain**

#### **✅ Advantages**
- **Larger Ecosystem**: More integrations and community support
- **Better Documentation**: Comprehensive docs and tutorials
- **Active Development**: More frequent updates and new features
- **Tool Integration**: Better support for external tools and APIs
- **Memory Management**: More sophisticated memory handling
- **Chain Composition**: Better support for complex workflows

#### **❌ Disadvantages**
- **Learning Curve**: Different API patterns and concepts
- **Migration Effort**: Significant refactoring required
- **Breaking Changes**: LangChain has more frequent breaking changes
- **Performance**: Potentially slower than LlamaIndex for some use cases

### **LangChain vs LlamaIndex Comparison**

| Aspect | LlamaIndex | LangChain |
|--------|------------|-----------|
| **Focus** | RAG-specific | General AI applications |
| **API Design** | Simple, focused | Comprehensive, flexible |
| **Learning Curve** | Moderate | Steeper |
| **Community** | Growing | Large, established |
| **Documentation** | Good | Excellent |
| **Performance** | Optimized for RAG | General purpose |
| **Ecosystem** | Smaller | Extensive |

---

## 🛠️ **Migration Implementation Examples**

### **1. LLM Component Migration**

#### **LlamaIndex Approach**
```python
from llama_index.llms.openai import OpenAI
from llama_index.llms.llama_cpp import LlamaCPP

class LLMComponent:
    def __init__(self, settings):
        if settings.llm.mode == "openai":
            self.llm = OpenAI(
                api_key=settings.openai.api_key,
                model=settings.openai.model
            )
        elif settings.llm.mode == "llamacpp":
            self.llm = LlamaCPP(
                model_path=settings.llamacpp.llm_hf_model_file
            )
```

#### **LangChain Approach**
```python
from langchain.llms import OpenAI
from langchain.llms import LlamaCpp

class LLMComponent:
    def __init__(self, settings):
        if settings.llm.mode == "openai":
            self.llm = OpenAI(
                openai_api_key=settings.openai.api_key,
                model_name=settings.openai.model
            )
        elif settings.llm.mode == "llamacpp":
            self.llm = LlamaCpp(
                model_path=settings.llamacpp.llm_hf_model_file
            )
```

### **2. RAG Pipeline Migration**

#### **LlamaIndex Approach**
```python
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader
from llama_index.core.query_engine import RetrieverQueryEngine

# Load and index documents
documents = SimpleDirectoryReader('data').load_data()
index = VectorStoreIndex.from_documents(documents)
query_engine = index.as_query_engine()

# Query
response = query_engine.query("What is AI?")
```

#### **LangChain Approach**
```python
from langchain.document_loaders import DirectoryLoader
from langchain.vectorstores import Chroma
from langchain.chains import RetrievalQA
from langchain.text_splitter import RecursiveCharacterTextSplitter

# Load and split documents
loader = DirectoryLoader('data')
documents = loader.load()
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
texts = text_splitter.split_documents(documents)

# Create vector store and QA chain
vectorstore = Chroma.from_documents(texts, embeddings)
qa_chain = RetrievalQA.from_chain_type(llm, retriever=vectorstore.as_retriever())

# Query
response = qa_chain.run("What is AI?")
```

---

## 🎯 **Recommendations**

### **For PrivateGPT Users**
- **Consider Migration**: If you need LangChain's extensive ecosystem
- **Timeline**: Plan for 2-4 weeks of development time
- **Risk**: High - significant refactoring required
- **Alternative**: Wait for LangChain integration or use both frameworks

### **For SmartyDoc Users**
- **Easier Migration**: Due to abstraction layer, changes are more contained
- **Timeline**: Plan for 1-2 weeks of development time
- **Risk**: Medium - core services need updating
- **Benefit**: Maintains zero-code-complexity philosophy

### **General Recommendations**

1. **Start Small**: Begin with one component (e.g., LLM service)
2. **Maintain Interfaces**: Keep the same public APIs for backward compatibility
3. **Test Thoroughly**: Ensure all functionality works after migration
4. **Document Changes**: Update documentation and examples
5. **Consider Hybrid**: Use both frameworks for different use cases

---

## 🔮 **Future Considerations**

### **LlamaIndex Evolution**
- **Growing Ecosystem**: More integrations and providers
- **Performance Focus**: Optimized for RAG use cases
- **Simpler API**: Easier to learn and use

### **LangChain Evolution**
- **Rapid Development**: New features and integrations
- **Enterprise Focus**: Better enterprise support
- **Tool Integration**: Enhanced tool and agent capabilities

### **Hybrid Approach**
Consider using both frameworks:
- **LlamaIndex**: For RAG-specific tasks
- **LangChain**: For general AI workflows and tool integration

---

## 📚 **Resources**

### **LangChain Documentation**
- [LangChain Docs](https://python.langchain.com/)
- [LangChain Community](https://github.com/langchain-ai/langchain)
- [Migration Guide](https://python.langchain.com/docs/guides/migration)

### **LlamaIndex Documentation**
- [LlamaIndex Docs](https://docs.llamaindex.ai/)
- [LlamaIndex Community](https://github.com/run-llama/llama_index)
- [RAG Best Practices](https://docs.llamaindex.ai/en/stable/guides/rag/rag_guidelines.html)

---

## 🎯 **Conclusion**

Switching from LlamaIndex to LangChain is **definitely possible** but requires significant effort:

- **PrivateGPT**: High complexity due to tight LlamaIndex integration
- **SmartyDoc**: Medium complexity due to abstraction layer

The decision should be based on:
1. **Specific needs** for LangChain's ecosystem
2. **Development resources** available for migration
3. **Timeline constraints** for the project
4. **Long-term strategy** for AI framework adoption

Both frameworks are excellent choices, and the migration is a strategic decision rather than a technical necessity.
