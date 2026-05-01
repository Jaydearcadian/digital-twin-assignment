# 🧠 Digital Twin AI Agent

A Retrieval-Augmented Generation (RAG) system that builds a "Digital Twin" capable of professionally representing a person and answering questions about their work — without hallucinating. Plus: automatic contact extraction when visitors introduce themselves.

Built with **DeepSeek** (LLM), **Gemini** (embeddings), **LiteLLM** (provider gateway), and **ChromaDB** (vector search).

---

## 🏗 Architecture

```
┌──────────────────────────────────┐
│         Streamlit UI             │
├──────────────────────────────────┤
│     LiteLLM Agent Loop           │
│  ┌────────────────────────────┐  │
│  │  Digital Twin Agent        │  │
│  │  Tools:                    │  │
│  │  • search_knowledge        │  │
│  │  • save_contact  (NEW!)    │  │
│  │  • scrape_github_profile   │  │
│  └────────────────────────────┘  │
├──────────────────────────────────┤
│  ChromaDB (local vector store)   │
│  + LiteLLM embeddings (Gemini)   │
└──────────────────────────────────┘
```

---

## 🆕 Homework: Contact Extraction

### Feature
The agent automatically detects when a user introduces themselves and saves structured contact information to CSV.

### Rules
- **Triggers on**: Explicit self-introductions ("Hi, I'm Alice from Acme Corp", "My name is Bob, I'm a recruiter...")
- **Does NOT trigger on**: Casual mentions ("I work at Google", "Google is great"), questions about companies/jobs in general
- **Extracts**: Name, Company, Role, Intent (Hiring, Collaboration, Investment, etc.), Notes

### Example 1: Triggers correctly (Hiring)

```
User: Hi, I am Alice Chen from Uber. I'm a recruiter looking to hire blockchain devs. Can we talk?

Agent: Great to meet you, Alice! I've noted your introduction and saved your information.
       [save_contact called → Alice Chen, Uber, Recruiter, Hiring]

       To answer your question — yes, absolutely, I'd be happy to talk!
       Here's my background: [retrieves knowledge about blockchain skills]
```

**CSV output:**
```
timestamp,name,company,role,intent,notes
2026-05-01T01:51:22,Alice Chen,Uber,Recruiter,Hiring,Alice is a recruiter from Uber looking to hire blockchain developers.
```

### Example 2: Triggers correctly (Collaboration)

```
User: My name is Marcus from Paradigm. We saw your work on PodMesh and would love to collaborate on agent infrastructure.

Agent: Hey Marcus, great to meet you! Thanks for reaching out from Paradigm.
       [save_contact called → Marcus, Paradigm, Not specified, Collaboration]

       Yes, I'm absolutely open to collaborating on agent infrastructure. PodMesh tackles
       the core challenge of giving autonomous agents safe, policy-bound spending power...
```

**CSV output:**
```
2026-05-01T01:55:35,Marcus,Paradigm,Not specified,Collaboration,"Interested in collaborating on agent infrastructure, specifically impressed by PodMesh on Solana."
```

### Example 3: Does NOT trigger (casual mention)

```
User: I work at Google. Tell me about your projects.

Agent: Here's a rundown of Jay's projects:
       [no save_contact call — correctly ignored]

       1. Autonomous Response System (GenLayer)
       2. Seismic Private Box
       3. Sozoku...
```

---

## ⚙️ Installation

```bash
# Clone
git clone https://github.com/Jaydearcadian/digital-twin.git
cd digital-twin

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env → add DEEPSEEK_API_KEY + GEMINI_API_KEY

# Run
streamlit run app.py
```

---

## 🛠 Tech Stack

- **LLM**: DeepSeek (`deepseek-chat`) via LiteLLM
- **Embeddings**: Google Gemini (`gemini-embedding-001`)
- **Vector Store**: ChromaDB
- **UI**: Streamlit
- **Provider Gateway**: LiteLLM (100+ model providers)

---

## 📁 Project Structure

```
digital-twin/
├── app.py                          # Streamlit UI
├── digital_twin/
│   ├── agent.py                    # LiteLLM agent loop with tool calling
│   ├── prompt.py                   # Persona instructions (inc. contact detection rules)
│   ├── tools/
│   │   ├── contact_extractor.py    # save_contact tool (NEW!)
│   │   ├── knowledge_search.py     # RAG search tool
│   │   ├── github_scraper.py       # GitHub profile scraper
│   │   ├── pdf_ingest.py           # PDF ingestion
│   │   └── web_scraper.py          # Web page scraper
│   └── rag/
│       ├── embeddings.py           # LiteLLM embeddings + ChromaDB
│       └── store.py                # Vector store singleton
├── knowledge/                      # Persona knowledge files (.txt)
├── contacts.csv                    # Saved contacts (auto-generated)
└── requirements.txt
```

---

## 🤝 Acknowledgment

Based on the [agent-workshop-digital-twin](https://github.com/cozfuttu/agent-workshop-digital-twin) workshop by Can Özfuttu for Ritual Foundation. Extended with LiteLLM provider gateway, Gemini embeddings, GitHub scraping, and contact extraction.
