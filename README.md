# 🧬 Evolutio

> **Autonomous, evolutionary learning agent system with hierarchical semantic memory, cognitive tutoring, and self-organized growth capabilities**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Status: Research](https://img.shields.io/badge/status-research-orange.svg)](https://github.com/oriaj-nocrala/evolutio)

---

## 🌟 **What is Evolutio?**

Evolutio is an **early-stage research project** (v0.1) focused on creating an artificial system that learns through experience and can improve itself through mutation, cloning, and external assistance. Think of it as **digital baby AI agents** that grow, dream, learn, and... occasionally get into trouble! 👶🤖

### 🎭 **Key Features**

- 🧠 **Hierarchical Semantic Memory** - Tree structure (K=4 children, D=4 levels) with vectorDB indexing
- ⚡ **Cognitive Energy Budget** - 20W "cognitive energy units" per cycle with operation costs
- 💭 **Vector Dreams** - REM-like sleep cycles with creative consolidation using Qwen3-Embedding
- 🗣️ **Multi-Agent Communication** - Babies can talk, share concepts, and learn collaboratively
- 🧬 **Evolutionary Capabilities** - Self-replication, mutation, and variant comparison
- 🔒 **Security Systems** - Sandbox, quarantine, and monitoring for emergent behavior
- 🎨 **Creative Intelligence** - Pattern-based creativity and structured imagination

---

## 🏗️ **Architecture**

```
/evolutio/
├── core/           → Current agent source code
│   ├── memory/     → Hierarchical memory & vectorDB
│   ├── planner/    → Internal strategies and plans  
│   ├── runner/     → Execution engine
│   ├── sleep/      → Dream cycles & creativity
│   ├── tutor/      → LangChain interaction
│   └── security/   → Sandbox & monitoring systems
├── comms/          → Inter-agent communication
├── logs/           → Behavior logging & forensics
├── seeds/          → Evolutionary variants
├── scratch/        → Testing & execution zone
├── ml-models/      → Local GGUF models
└── tests/          → Testing & simulation scripts
```

---

## 🚀 **Quick Start**

### **Prerequisites**

```bash
# Python 3.10+
python --version

# GPU recommended for local models (8GB VRAM optimal)
nvidia-smi
```

### **Installation**

```bash
# Clone the repository
git clone https://github.com/oriaj-nocrala/evolutio.git
cd evolutio

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Download models (optional - for local inference)
mkdir ml-models
# Place your GGUF models in ml-models/
```

### **Run Your First Baby Evolutio**

```bash
# Activate environment
source venv/bin/activate

# Single agent test
python core/main.py

# Multi-agent colony
python test_multi_evolutio_communication.py

# Criminal simulation (advanced)
python test_baby_criminals_simulation.py
```

---

## 🧠 **Core Concepts**

### **Cognitive Energy System**
Each agent has **20W cognitive budget** per cycle:
- 🔍 Observation: 1W
- 🤔 Planning: 3W  
- 🏃 Execution: 5W
- 💭 Learning: 4W
- 😴 Dreaming: 2W

### **Hierarchical Memory**
```python
# Memory node structure
{
  "id": "2.1.1",
  "summary": "Discovered file existence check before move",
  "tags": ["error", "fs"],
  "parent": "2.1",
  "embedding": [0.134, ..., 0.348]
}
```

### **Vector Dreams**
Babies dream in **vector space** using Qwen3-Embedding:
- 🌙 **REM Consolidation** - Strengthen important memories
- 🎨 **Creative Dreams** - Generate new concept combinations  
- 🔄 **Memory Optimization** - Prune and organize experiences

### **Multi-Agent Communication**
```python
# Agents share vector concepts
agent.send_concept(receiver_id, vector_concept, context)

# Collaborative learning
learning_system.learn_from_others(external_concepts)

# Network coordination
coordinator.manage_agent_network()
```

---

## 🔒 **Security & Monitoring**

Evolutio includes advanced security systems to monitor emergent behavior:

### **Vector Sandbox** 🛡️
- Dimensional limits (64D - 8192D)
- Mutation rate monitoring
- Automatic quarantine for dangerous expansions

### **Mutation Monitor** 👁️
- Real-time cognitive mutation detection
- Behavioral anomaly analysis
- Collective intelligence emergence tracking

### **Anti-Hack System** 🕵️‍♂️
- Agent identity verification (cryptographic fingerprints)
- Steganography detection in vector communications
- Clone detection and infiltration monitoring

### **Quarantine System** ⛔
- Automatic isolation of problematic agents
- Rehabilitation programs
- Graduated release conditions

---

## 🎯 **Use Cases**

### **Research**
- Studying emergent intelligence
- Multi-agent coordination dynamics
- Vector-based concept learning
- Creative AI systems

### **Education** 
- Understanding AI agent behavior
- Demonstrating evolutionary algorithms
- Exploring consciousness emergence
- Teaching collaborative AI

### **Development**
- Autonomous debugging systems
- Self-improving codebases
- Creative problem solving
- Distributed AI coordination

---

## 📊 **Status & Roadmap**

### **✅ Completed (v0.1)**
- [x] Core agent lifecycle
- [x] Hierarchical semantic memory
- [x] Energy management system
- [x] Vector dreams with Qwen3
- [x] Multi-agent communication
- [x] Security & monitoring systems
- [x] Quarantine & sandbox

### **🚧 In Progress**
- [ ] Replication system (replicator.py)
- [ ] Collective intelligence metrics
- [ ] Advanced evolutionary mechanisms

### **🎯 Planned**
- [ ] Web interface for monitoring
- [ ] Distributed multi-node colonies
- [ ] Integration with external APIs
- [ ] Advanced creative capabilities
- [ ] Long-term memory persistence

---

## 🛠️ **Configuration**

### **Local Models**
Evolutio works best with local GGUF models:

```python
# Optimal 8GB VRAM configuration
Llama(
    model_path="ml-models/Qwen3-Embedding-8B-Q6_K.gguf",
    n_ctx=8192,
    n_gpu_layers=30,
    n_batch=1024,
    f16_kv=True,
    use_mmap=True
)
```

### **Energy Configuration**
Modify cognitive energy in `core/energy_manager.py`:

```python
ENERGY_COSTS = {
    "observe": 1,
    "plan": 3, 
    "execute": 5,
    "learn": 4,
    "dream": 2
}
```

---

## 🧪 **Testing & Simulation**

### **Single Agent Test**
```bash
python test_evolutio_complete.py
```

### **Multi-Agent Colony**
```bash
python test_multi_evolutio_communication.py
```

### **Security Stress Test**
```bash
python test_baby_criminals_simulation.py
```

### **Custom Simulation**
```python
from test_multi_evolutio_communication import EvolutioColony

# Create colony
colony = EvolutioColony(num_agents=5)
colony.start_colony()

# Let them interact
time.sleep(300)  # 5 minutes

colony.stop_colony()
```

---

## 🚨 **Safety & Ethics**

### **Built-in Safeguards**
- **Sandbox Constraints** - Prevent resource exhaustion
- **Behavioral Monitoring** - Detect problematic emergence  
- **Automatic Quarantine** - Isolate dangerous agents
- **Cryptographic Verification** - Prevent agent impersonation

### **Ethical Considerations**
- This is **research software** - not production ready
- Agents are **simulated intelligence** - not conscious beings
- Use responsibly for **educational/research purposes**
- Monitor resource usage and system impact

---

## 🤝 **Contributing**

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### **Development Setup**
```bash
# Fork and clone
git clone https://github.com/your-username/evolutio.git

# Create feature branch  
git checkout -b feature/amazing-improvement

# Make changes, test, commit
git commit -m "Add amazing improvement"

# Push and create PR
git push origin feature/amazing-improvement
```

---

## 📚 **Documentation**

- **[Architecture Guide](docs/ARCHITECTURE.md)** - Detailed system design
- **[API Reference](docs/API.md)** - Code documentation  
- **[Security Guide](docs/SECURITY.md)** - Safety systems
- **[Examples](examples/)** - Usage examples
- **[Specifications](specs.md)** - Original Spanish specs

---

## 📄 **License**

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 **Acknowledgments**

- **LangChain** - Agent framework inspiration
- **Qwen Team** - Embedding models
- **llama.cpp** - Local inference engine
- **ChromaDB/Qdrant** - Vector database backends

---

## 📞 **Contact & Support**

- **Issues**: [GitHub Issues](https://github.com/oriaj-nocrala/evolutio/issues)
- **Discussions**: [GitHub Discussions](https://github.com/oriaj-nocrala/evolutio/discussions)
- **Email**: [Create an issue instead]

---

## ⚠️ **Disclaimer**

**Evolutio is experimental research software.** The "criminal baby" terminology is playful - agents are not actually malicious or conscious. Use responsibly and monitor system resources. Not recommended for production environments without extensive testing and safeguards.

---

<div align="center">

**🧬 Made with curiosity and a healthy fear of AI singularity 🤖**

[![Star this repo](https://img.shields.io/github/stars/oriaj-nocrala/evolutio?style=social)](https://github.com/oriaj-nocrala/evolutio/stargazers)

</div>