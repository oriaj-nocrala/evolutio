# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Evolutio is an autonomous, evolutionary learning agent system with hierarchical semantic memory, cognitive tutoring, and self-organized growth capabilities. This is an early-stage research project (v0.1) focused on creating an artificial system that learns through experience and can improve itself through mutation, cloning, and external assistance.

## Architecture

### Core System Structure

The project follows the directory structure defined in `specs.md`:

```
/evolutio/
├── core/         → Current agent source code
├── memory/       → Semantic tree and vectorDB (memory and search)
├── planner/      → Internal strategies and plans
├── tutor/        → LangChain interaction
├── logs/         → Behavior logging
├── seeds/        → Old versions / evolutionary variants
├── scratch/      → Testing / execution zone
├── comms/        → (optional) Inter-agent communication channel
```

### Key Components

- **Hierarchical Memory System**: Tree structure (K=4 children, D=4 levels) with semantic indexing via vectorDB
- **Cognitive Budget**: 20 "cognitive energy units" per cycle, with operation costs defined in specs
- **LangChain Tutor**: Provides guidance without direct control via tools (FileTool, ShellTool, CritiqueTool, SpawnTool, MemoryTool)
- **Evolutionary Capabilities**: Self-replication, mutation, and variant comparison

## Current Implementation Status

This is a **specification-stage project**. The main implementation exists as:
- `specs.md`: Complete technical specification in Spanish
- `examples/property_rag_chain.py`: Example LangChain RAG implementation (likely reference code)
- `examples/VRAM_LIMITS.md`: GPU configuration documentation for local models

## Local ML Models

The project uses local GGUF models for embeddings and language processing:
- **Embedding Model**: `Qwen3-Embedding-8B-Q6_K.gguf`
- **Language Model**: `DeepSeek-R1-0528-Qwen3-8B-Q6_K.gguf`

### Optimal GPU Configuration (8GB VRAM)
```python
# Aggressive configuration that works
Llama(
    n_ctx=8192,          # 8K context
    n_gpu_layers=30,     # 30 GPU layers
    n_batch=1024,        # Large batch
    n_threads=6,         # 6 threads
    f16_kv=True,         # FP16 for KV cache
    use_mmap=True,       # Memory mapping
    use_mlock=False      # No memory lock
)
```

## Development Approach

### Memory Node Structure
```json
{
  "id": "2.1.1",
  "summary": "Descubrí que debía verificar existencia del archivo antes de moverlo",
  "tags": ["error", "fs"],
  "parent": "2.1",
  "embedding": [0.134, ..., 0.348]
}
```

### Agent Lifecycle
1. Observe environment, state, and memories
2. Evaluate situation (success, error, stagnation)
3. Decide to act, mutate, or consult tutor
4. Execute action (new plan, new file, review)
5. Record experience as new tree node
6. Adapt, prune, or reinforce based on result

### Core Modules to Build
- `core/main.py`: Main cycle
- `core/memory/tree_memory.py`: Hierarchical management
- `core/memory/vector_memory.py`: Semantic indexing
- `core/planner/planner.py`: Action generation
- `core/runner/executor.py`: Execution + validation
- `core/core/energy_manager.py`: 20W budget simulation
- `core/replicator.py`: Cloning, evolutionary versioning
- `core/tutor/tutor_client.py`: LangChain tutor integration

## Dependencies

Based on the example code:
- Python 3.10+
- LangChain
- VectorDB: ChromaDB or Qdrant
- Embedding models: sentence-transformers, Instructor, or similar
- llama-cpp-python for local GGUF models
- Optional: Local LLM (Mistral, LLaMA.cpp, etc.)

## Test Cases (from specs)

- [ ] Create and register useful node in tree
- [ ] Query vectorDB to solve similar problem
- [ ] Exceed energy limit and prioritize actions
- [ ] Self-clone when detecting evolution point
- [ ] Consult tutor after 3 errors
- [ ] Communicate (fictitiously) with another Evolutio agent

## Language Note

The project documentation is primarily in Spanish (`specs.md`), reflecting the original research context. The system is designed as a Spanish-language AI agent but the code implementation should follow standard English conventions.