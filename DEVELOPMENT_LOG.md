# SDN Router Development Log

## Purpose
This file maintains a history of development work, design decisions, and project context across Claude Code chat sessions. Share this file at the start of each new chat for full context.

---

## Project Overview
- **Project**: SDN (Software-Defined Networking) Router with Conversational AI
- **Current Version**: V3 (LLM-integrated)
- **Key Tech**: OS-KEN OpenFlow Controller, Groq LLM API, Flask REST API, WebSocket
- **Entry Point**: `controller/launcher_v3.py`
- **Web UI**: Port 8080, `web/index.html`
- **OpenFlow**: Port 6653

---

## Session History

### Session 1 - [2025-11-02] - Initial Project Review
**Status**: Exploration & Context Building
**What Was Done**:
- Reviewed entire project structure
- Documented architecture and components
- Identified key modules:
  - `api_server_v3.py` - Flask REST API with SocketIO
  - `sdn_controller_v2.py` - OS-KEN OpenFlow controller
  - `conversation_manager.py` - Groq LLM integration
  - `intent_parser.py` - Natural language to network policy
  - `qos_manager.py` - QoS management
- Current git status reviewed: Multiple modified files in venv and logs

**Architecture Understanding**:
```
User → Flask API (8080) → Conversation Manager (Groq LLM)
                       → Intent Parser
                       → SDN Controller (OS-KEN)
                       → OpenFlow Protocol (6653)
                       → OVS/Switches
```

**Key Dependencies**:
- os-ken==2.7.0 (SDN framework)
- groq==0.11.0 (LLM API)
- flask==3.0.0 + flask-socketio==5.3.5
- python-dotenv (for Groq API key)

**Configuration**:
- Groq Model: `llama-3.3-70b-versatile`
- Max chat history: 10 messages
- Conversation timeout: 300 seconds

**Current Issues/Observations**:
- Multiple backup files in venv/ (version updates in progress)
- Logs show active development
- .gitignore added to protect API keys

**Next Steps** (TBD):
- TBD - awaiting user requirements

---

## Feature Requests & Enhancements

### Active Features
- [ ] Feature 1 (TBD)
- [ ] Feature 2 (TBD)

### Completed Features
- ✅ V3 LLM Integration (Groq API)
- ✅ Conversational Intent Processing
- ✅ Real-time WebSocket Updates
- ✅ Network Topology Visualization

---

## Known Issues & Blockers

| Issue | Status | Notes |
|-------|--------|-------|
| TBD | TBD | TBD |

---

## Code Changes Made

### Session 1
- No code changes (exploration only)
- Plan: Document existing implementation

---

## Architecture Decisions

### Design Patterns Used
1. **Event-Driven**: OS-KEN event system for switch management
2. **Stateful Sessions**: Per-user conversation history in ConversationManager
3. **Intent-Based Networking**: User commands → LLM → Network Policies
4. **WebSocket Real-time**: SocketIO for live topology/stats updates

### Technology Choices
- **Why Groq LLM?**: Fast inference, good for real-time network commands
- **Why OS-KEN?**: Mature OpenFlow controller with good Python integration
- **Why Flask?**: Lightweight, integrates well with SocketIO

---

## Testing & Deployment

### Test Plan
- TBD

### Deployment Checklist
- [ ] API key configured in `.env`
- [ ] Virtual switch (OVS) setup
- [ ] Controller startup verified
- [ ] Web UI accessible at http://localhost:8080

### Startup Command
```bash
sudo ./start_conversational.sh
```

---

## Documentation & Resources

### Key Files Reference
```
controller/
  ├── launcher_v3.py (main entry)
  ├── api_server_v3.py (REST API)
  ├── sdn_controller_v2.py (OpenFlow)
  ├── conversation_manager.py (LLM)
  ├── intent_parser.py (NLP→Policy)
  └── qos_manager.py (QoS rules)

web/
  ├── index.html (main dashboard)
  └── topology.html (topo visualization)

config/
  └── controller.yaml (configuration)

scripts/
  ├── init_ovs.sh (setup OVS)
  ├── setup_network.sh (create test network)
  └── cleanup scripts
```

### API Endpoints Summary
- `GET /api/health` - Server status
- `GET /api/topology` - Switch/flow info
- `GET /api/flows` - Active network flows
- `GET /api/stats` - Network statistics
- `GET /api/intents` - Active intents/policies
- `POST /api/chat` - Chat with LLM
- `DELETE /api/intents/<id>` - Delete intent

---

## Notes for Future Sessions

**Important Context**:
- This is an active LLM-integrated project using Groq API
- Multiple version iterations exist (V1, V2, V3) - V3 is current
- Project uses OpenFlow 1.3 with virtual switches
- Conversational AI is the primary UI paradigm

**To Share in Next Chat**:
1. Latest git status
2. Any changes to requirements.txt
3. Test results or errors encountered
4. Features currently being developed

---

**Last Updated**: 2025-11-02 (Session 1)
