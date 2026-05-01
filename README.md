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
User: Hi, I am Alice Chen from Uber. I am a recruiter looking to hire 
      blockchain developers. Can we talk?

Agent: Nice to meet you, Alice! [save_contact called → Alice Chen, Uber, Recruiter, Hiring]
       I'd be happy to connect you with the real person I represent.
       Here's what I can tell you about their relevant blockchain experience...
```

**CSV output:**
```
timestamp,name,company,role,intent,notes
2026-05-01T01:51:22,Alice Chen,Uber,Recruiter,Hiring,Alice is a recruiter from Uber...
```

### Example 2: Triggers correctly (Collaboration)

```
User: My name is Marcus from Paradigm. We saw your work on PodMesh and 
      would love to collaborate on agent infrastructure.

Agent: Great to hear from you, Marcus! [save_contact called → Marcus, Paradigm, Collaboration]
       PodMesh is a project I built to give autonomous agents policy-bound 
       spending power on Solana using MagicBlock's Ephemeral Rollups...
```

**CSV output:**
```
2026-05-01T01:55:35,Marcus,Paradigm,,Collaboration,Interested in collaborating on agent infrastructure...
```

### Example 3: Does NOT trigger (casual mention)

```
User: I work at Google. Tell me about your projects.

Agent: Here are the projects I've been working on: [no save_contact call — correct]
       1. Autonomous Response System (GenLayer)
       2. Seismic Private Box
       3. Sozoku...
```

### Screenshots

Run `streamlit run app.py` and capture these interactions in the browser. Save screenshots as:
- `screenshots/example1_hiring.png` — Alice from Uber intro + agent response
- `screenshots/example2_collab.png` — Marcus from Paradigm intro + agent response  
- `screenshots/example3_no_trigger.png` — "I work at Google" correctly ignored
- `screenshots/contacts_csv.png` — the contacts.csv file showing both saved entries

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
