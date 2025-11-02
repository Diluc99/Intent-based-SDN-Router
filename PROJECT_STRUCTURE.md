# SDN Router - Complete Project Structure

## Overview
Complete mapping of all directories and files with their purposes, descriptions, and relationships.

---

## Root Directory: `/sdn-router/`

**Purpose**: Main project directory containing all source code, configuration, scripts, and documentation.

```
sdn-router/
├── controller/           ← Core SDN & API Logic (Python)
├── web/                  ← Frontend UI (HTML/CSS/JavaScript)
├── scripts/              ← Utility & setup scripts (Bash)
├── config/               ← Configuration files
├── test/                 ← Test scripts
├── logs/                 ← Runtime logs
├── .claude/              ← Claude Code settings
├── .vscode/              ← VS Code settings
├── .gitignore            ← Git ignore rules
├── DEVELOPMENT_LOG.md    ← Chat history & context (NEW)
├── PROJECT_STRUCTURE.md  ← This file
├── requirements.txt      ← Python dependencies
├── package.json          ← Node.js dependencies
├── package-lock.json     ← Node.js dependency lock
├── *.sh files            ← Startup/shutdown scripts
└── .env                  ← Environment variables (API keys)
```

---

# DETAILED DIRECTORY STRUCTURE

## 1. `/controller/` - SDN Controller & API Backend

**Purpose**: Core Python application containing OpenFlow controller, REST API, and LLM integration.

```
controller/
├── ACTIVE PRODUCTION FILES (V3 - Current)
│   ├── launcher_v3.py           ← MAIN ENTRY POINT
│   ├── api_server_v3.py         ← REST API + WebSocket server
│   ├── sdn_controller_v2.py     ← OS-KEN OpenFlow controller
│   ├── conversation_manager.py  ← LLM & chat management
│   ├── intent_parser.py         ← NLP to network policy
│   └── qos_manager.py           ← QoS & traffic shaping
│
├── LEGACY V2 FILES
│   ├── launcher_v2.py           ← V2 entry point
│   ├── api_server_v2.py         ← V2 REST API
│   └── intent_parser_v2.py      ← V2 intent parsing
│
├── LEGACY V1 FILES
│   ├── launcher.py              ← V1 entry point
│   ├── api_server.py            ← V1 REST API
│   └── sdn_controller.py        ← V1 OpenFlow controller
│
├── UTILITY FILES
│   ├── generate_traffic.py      ← Traffic simulation
│   ├── h1, h2                   ← Host/namespace files
│   └── .h (hidden files)        ← Temp/config files
│
└── BACKUP FILES (deprecated)
    ├── *.backup, *.bak, *.save  ← Version backups
    └── *.old                    ← Old versions
```

### Key Files Details

#### **launcher_v3.py** (Entry Point)
- **Purpose**: Main application launcher
- **Functionality**:
  - Loads environment variables from `.env`
  - Validates Groq API key
  - Initializes ConversationManager
  - Starts Flask API server in separate thread
  - Waits for API health check
  - Launches OS-KEN OpenFlow manager
  - Listens for switch connections on port 6653
- **Command**: `python3 controller/launcher_v3.py` or `sudo ./start_conversational.sh`

#### **api_server_v3.py** (~320 lines)
- **Purpose**: REST API server with WebSocket support
- **Framework**: Flask + Flask-SocketIO + Eventlet
- **Functionality**:
  - Serves web UI (index.html) on port 8080
  - CORS-enabled for cross-origin requests
  - Real-time updates via WebSocket
  - REST endpoints for network management
- **Key Routes**:
  ```
  GET  /                        → Serve index.html
  GET  /topology                → Serve topology.html
  GET  /api/health              → Server status
  GET  /api/topology            → Switch/datapath info
  GET  /api/flows               → Active network flows
  GET  /api/stats               → Network statistics
  GET  /api/intents             → Active intents/policies
  POST /api/chat                → Chat with LLM
  POST /api/chat/<user_id>      → User-specific chat
  DELETE /api/intents/<id>      → Delete intent
  POST /api/chat/<user_id>/clear → Clear chat history
  ```
- **WebSocket Events**:
  - `connect` - Client connects
  - `disconnect` - Client disconnects
  - `request_stats` - Request network stats update
  - Emits: `topology_update`, `stats_update`, `chat_response`

#### **sdn_controller_v2.py** (~400+ lines)
- **Purpose**: Core OpenFlow controller implementation
- **Framework**: OS-KEN (OpenFlow Controller Framework)
- **Functionality**:
  - Manages OpenFlow switches
  - Installs flow rules
  - Handles packet-in events
  - Collects switch/port/flow statistics
  - Monitors network load
  - Applies/deletes intents (network policies)
- **Key Classes**:
  - `SimpleSwitch13` - Main application class
- **Key Methods**:
  - `_state_change_handler()` - Switch connect/disconnect
  - `switch_features_handler()` - Install default flows
  - `packet_in_handler()` - Handle unmatched packets
  - `add_flow()` - Install flow rule to switch
  - `get_intents()` - Get active intents
  - `delete_intent()` - Remove intent
  - `_monitor()` - Periodic statistics collection
  - `get_network_load()` - Calculate network metrics
- **Event Handlers**:
  - Switch connection/disconnection
  - Packet-in events
  - Statistics replies
  - Flow and port stats collection

#### **conversation_manager.py** (~240 lines)
- **Purpose**: Manages LLM-based conversation sessions
- **Framework**: Groq API (llama-3.3-70b-versatile model)
- **Functionality**:
  - Maintains per-user chat history (10 messages max)
  - Sends user messages to Groq LLM
  - Manages conversation sessions (300s timeout)
  - Creates SDN-specific system prompts
  - Tests Groq connection on initialization
- **Key Methods**:
  - `__init__()` - Initialize with Groq API key
  - `_test_groq_connection()` - Verify API connectivity
  - `process_message()` - Send message to LLM
  - `_create_system_prompt()` - Build SDN prompt
  - `get_conversation()` - Retrieve session history
  - `clear_conversation()` - Reset user history
- **Configuration**:
  - Model: `llama-3.3-70b-versatile`
  - Max history: 10 messages
  - Timeout: 300 seconds
  - API key: from `.env` (GROQ_API_KEY)

#### **intent_parser.py** & **intent_parser_v2.py**
- **Purpose**: Parse user intents into network policies
- **Functionality**:
  - Pattern matching for network commands
  - Convert natural language → network rules
  - Extract QoS parameters (bandwidth, latency)
  - Generate OpenFlow rules
  - Support access control, traffic shaping, QoS
- **Example Intents**:
  - "Block gaming ports" → Install blocking rules
  - "Limit bandwidth to 10Mbps" → Rate limiting
  - "Prioritize video traffic" → QoS rules

#### **qos_manager.py** (~150 lines)
- **Purpose**: Quality of Service management
- **Functionality**:
  - Bandwidth limiting configuration
  - Traffic prioritization rules
  - Rate limiting per flow
  - Queue management
- **Key Methods**:
  - `limit_bandwidth()` - Apply bandwidth limits
  - `prioritize_traffic()` - Set priority levels
  - `apply_qos_rule()` - Apply QoS policy

#### **generate_traffic.py**
- **Purpose**: Traffic simulation utility
- **Functionality**:
  - Generate simulated network traffic
  - Useful for testing without real traffic
  - Populate network statistics

---

## 2. `/web/` - Frontend UI

**Purpose**: HTML/CSS/JavaScript web interface for network visualization and control.

```
web/
├── ACTIVE PRODUCTION
│   └── index.html           ← Current main dashboard (V3)
│
├── ALTERNATE VERSIONS
│   ├── index_v3.html        ← V3 variant
│   ├── index_v2.html        ← V2 variant
│   └── index.html.backup    ← Backup copy
│
├── VISUALIZATION
│   └── topology.html        ← Network topology visualization
│
└── UTILITIES
    └── update_index.sh      ← Script to update HTML
```

### Key Files Details

#### **index.html** (Main Dashboard)
- **Purpose**: Primary web interface
- **Technology**: HTML5, Tailwind CSS, Socket.IO client
- **Features**:
  - Network topology visualization (canvas-based)
  - Chat interface for LLM commands
  - Real-time statistics display
  - Active intents/rules list
  - Switch and flow monitoring
  - Responsive design
- **Components**:
  - Topology canvas - Shows switches and connections
  - Stats panel - Throughput, latency, packet loss
  - Chat box - User commands & LLM responses
  - Intents panel - Active network policies
- **Real-time Updates**: Via WebSocket (Socket.IO)
  - Receives: `topology_update`, `stats_update`
  - Sends: `request_stats`, chat messages

#### **topology.html**
- **Purpose**: Dedicated network topology visualization
- **Features**:
  - Interactive switch graph
  - Flow visualization
  - Link statistics
  - Expandable details view

#### **Styling**
- **Framework**: Tailwind CSS 4.1.14 (utility-first CSS)
- **Files**: Styles included in HTML via Tailwind CDN

---

## 3. `/config/` - Configuration Files

**Purpose**: Application configuration and policy definitions.

```
config/
└── controller.yaml  ← Main controller configuration
```

### Key Files Details

#### **controller.yaml**
- **Purpose**: Controller settings and policy configuration
- **Content**:
  ```yaml
  controller:
    name: "Virtual SDN Router"
    version: "1.0.0"
    listen_port: 6653              # OpenFlow controller port
    api_port: 8080                 # REST API port

  intents:
    default_priority: 1
    policies:
      - QoS Priority
      - Load Balance
      - SSL Inspection
      - Traffic Shaping

  openflow:
    version: "1.3"
    echo_interval: 15
    max_unreplied_echo: 3
  ```
- **Use**: Loaded by launcher at startup

---

## 4. `/scripts/` - Utility & Setup Scripts

**Purpose**: Bash scripts for installation, network setup, and maintenance.

```
scripts/
├── START/SETUP SCRIPTS
│   ├── init_ovs.sh              ← Initialize Open vSwitch
│   ├── setup_network.sh         ← Create test network topology
│   └── start_conversational.sh  ← Start V3 with LLM
│
├── CLEANUP SCRIPTS
│   ├── cleanup_network.sh       ← Teardown test network
│   └── deep_cleanup.sh          ← Complete system cleanup
│
└── VERIFICATION
    └── check_dependencies.sh    ← Verify installed packages
```

### Key Files Details

#### **init_ovs.sh**
- **Purpose**: Initialize Open vSwitch (virtual switch software)
- **Functionality**:
  - Create virtual switch bridges
  - Add ports to bridges
  - Set up datapath
  - Configure switch connection to controller
- **Usage**: `sudo ./scripts/init_ovs.sh`

#### **setup_network.sh**
- **Purpose**: Create test network topology
- **Functionality**:
  - Create network namespaces (virtual hosts)
  - Connect namespaces to OVS bridges
  - Configure IP addresses
  - Set up routing
- **Usage**: `sudo ./scripts/setup_network.sh`

#### **cleanup_network.sh**
- **Purpose**: Teardown test network
- **Functionality**:
  - Remove network namespaces
  - Delete OVS bridges
  - Restore original system state
- **Usage**: `sudo ./scripts/cleanup_network.sh`

#### **check_dependencies.sh**
- **Purpose**: Verify all required packages installed
- **Checks**:
  - Python 3.12+
  - OS-KEN framework
  - Flask & Flask-SocketIO
  - Groq API library
  - Open vSwitch
  - Node.js (for frontend)
- **Usage**: `./scripts/check_dependencies.sh`

#### **start_conversational.sh**
- **Purpose**: Start V3 conversational controller
- **Functionality**:
  - Validate Groq API key
  - Set environment variables
  - Start launcher_v3.py with sudo
  - Log output to logs/
- **Usage**: `sudo ./scripts/start_conversational.sh`

---

## 5. `/test/` - Test Scripts

**Purpose**: Testing and validation scripts.

```
test/
├── comprehensive_test.sh    ← Full system test suite
└── test_connectivity.sh     ← Network connectivity test
```

### Key Files Details

#### **comprehensive_test.sh**
- **Purpose**: Full application testing
- **Tests**:
  - API endpoints reachability
  - WebSocket connectivity
  - Controller health
  - LLM responsiveness
  - Network flow creation
- **Usage**: `./test/comprehensive_test.sh`

#### **test_connectivity.sh**
- **Purpose**: Test network connectivity
- **Tests**:
  - Ping between virtual hosts
  - Switch reachability
  - Port connectivity
  - Path verification
- **Usage**: `./test/test_connectivity.sh`

---

## 6. `/logs/` - Application Logs

**Purpose**: Runtime logs from application execution.

```
logs/
├── controller.log      ← SDN controller logs
├── web.log            ← API server logs
├── startup.log        ← Startup sequence logs
├── manual_start.log   ← Manual launch logs
└── stop_all.log       ← Shutdown logs
```

### Log Files Details

#### **controller.log**
- **Content**: OS-KEN controller events
  - Switch connections/disconnections
  - Flow installations
  - Statistics collections
  - OpenFlow events
  - Error messages

#### **web.log**
- **Content**: Flask/API server events
  - HTTP requests
  - WebSocket connections
  - Chat interactions
  - API endpoint calls
  - Error traces

#### **startup.log**, **manual_start.log**, **stop_all.log**
- **Content**: Startup/shutdown process logs
  - Initialization steps
  - Port bindings
  - Service status
  - Cleanup operations

---

## 7. `/` Root Startup/Shutdown Scripts

**Purpose**: High-level scripts for starting and stopping services.

```
root/
├── START SCRIPTS
│   ├── start.sh               ← Generic start (redirects to v3)
│   ├── start_all.sh           ← Start all components
│   ├── start_complete.sh      ← Start with full setup
│   ├── start_conversational.sh ← Start V3 (main)
│   ├── start_v2.sh            ← Start V2 (legacy)
│   └── start_sequence.sh      ← Sequenced startup
│
└── STOP SCRIPTS
    ├── stop_all.sh            ← Stop all services
    └── stop_complete.sh       ← Full teardown
```

### Key Scripts Details

#### **start_conversational.sh** (MAIN SCRIPT)
```bash
#!/bin/bash
# Starts the conversational V3 controller
# Steps:
# 1. Check .env for GROQ_API_KEY
# 2. Export environment variables
# 3. Run launcher_v3.py with sudo (needs network access)
# 4. Tail logs in real-time
```
- **Usage**: `./start_conversational.sh`
- **Output**: Real-time logs of controller startup

#### **start_complete.sh**
- **Steps**:
  1. Initialize OVS (`init_ovs.sh`)
  2. Setup test network (`setup_network.sh`)
  3. Start controller (`start_conversational.sh`)
- **Usage**: `./start_complete.sh` (Full deployment)

#### **stop_all.sh**
- **Functionality**:
  - Kill Python controller process
  - Stop Flask API server
  - Clean up temporary files
  - Log shutdown events
- **Usage**: `./stop_all.sh`

#### **stop_complete.sh**
- **Functionality**:
  - Stop all services (stop_all.sh)
  - Cleanup network (cleanup_network.sh)
  - Remove OVS bridges
- **Usage**: `./stop_complete.sh` (Full cleanup)

---

## 8. `/` Root Configuration Files

**Purpose**: Project-level configuration files.

```
root/
├── .env                     ← Environment variables (SENSITIVE!)
├── requirements.txt         ← Python dependencies
├── package.json            ← Node.js dependencies
├── package-lock.json       ← Node.js lockfile
├── .gitignore              ← Git ignore patterns
├── .claude/                ← Claude Code settings
├── .vscode/                ← VS Code settings
└── DEVELOPMENT_LOG.md      ← Chat history
```

### Key Files Details

#### **.env** (CRITICAL - DO NOT COMMIT)
```
GROQ_API_KEY=gsk_XXX...         # Groq API key
GROQ_MODEL=llama-3.3-70b-versatile
USE_LLM=true
MAX_CHAT_HISTORY=10
CONVERSATION_TIMEOUT=300
API_PORT=8080
```
- **Purpose**: Sensitive configuration
- **Gitignore**: YES - Never commit this file
- **Security**: Keep API key confidential

#### **requirements.txt**
```
os-ken==2.7.0              # SDN/OpenFlow framework
flask==3.0.0               # REST API
flask-cors==4.0.0          # CORS support
flask-socketio==5.3.5      # WebSocket
python-socketio==5.9.0     # Socket.IO protocol
eventlet==0.35.2           # Async networking
groq==0.11.0               # LLM API
python-dotenv==1.0.0       # Environment loading
requests==2.31.0           # HTTP client
urllib3==2.1.0             # HTTP utilities
six==1.16.0                # Python 2/3 compat
python-dateutil==2.8.2     # Date utilities
```
- **Usage**: `pip install -r requirements.txt`
- **Purpose**: Declares Python dependencies
- **Update**: When adding new Python packages

#### **package.json**
```json
{
  "name": "sdn-router",
  "dependencies": {
    "tailwindcss": "^4.1.14"
  }
}
```
- **Purpose**: Node.js frontend dependencies
- **Usage**: `npm install`
- **Currently Used**: Tailwind CSS for styling

#### **.gitignore**
- **Purpose**: Prevent sensitive files from git
- **Ignores**:
  - `.env` (API keys)
  - `venv/` (virtual environment)
  - `__pycache__/`, `*.pyc` (Python cache)
  - `node_modules/` (npm packages)
  - `logs/` (runtime logs)
  - `*.backup`, `*.bak` (backup files)
  - `.DS_Store` (macOS)

#### **.claude/settings.local.json**
- **Purpose**: Claude Code IDE local settings
- **Content**: Editor configuration, formatting rules

#### **.vscode/settings.json**
- **Purpose**: VS Code editor settings
- **Content**: Python paths, linting, formatting

---

## 9. `/` Root Documentation Files

**Purpose**: Project documentation.

```
root/
├── DEVELOPMENT_LOG.md       ← Chat history & context (NEW)
└── PROJECT_STRUCTURE.md     ← This file
```

### Key Files Details

#### **DEVELOPMENT_LOG.md** (NEW)
- **Purpose**: Maintain conversation history across Claude Code sessions
- **Content**:
  - Session summaries
  - Features worked on
  - Known issues
  - Architecture decisions
  - Testing notes
  - Code changes
- **Update**: After each chat session
- **Usage**: Share at start of new chat for context

#### **PROJECT_STRUCTURE.md** (This File)
- **Purpose**: Complete project documentation
- **Content**: Every directory and file with purpose
- **Update**: When adding new directories/files

---

## 10. Backup & Deprecated Files

**Purpose**: Version control and rollback capability.

```
controller/*.backup           ← Production backups
controller/*.bak             ← Version variants
controller/*.old             ← Old versions
controller/*.save            ← Autosaves
web/*.backup                 ← Web UI backups
requirements.txt.backup      ← Requirements history
```

**Purpose**:
- Preserve working versions
- Enable quick rollback
- Compare different implementations
- Historical reference

**Status**: Can be safely deleted after deployment confirmation

---

## File Dependency Map

```
launcher_v3.py (ENTRY)
    ├→ api_server_v3.py
    │   ├→ sdn_controller_v2.py
    │   ├→ conversation_manager.py
    │   └→ web/index.html (served)
    │
    ├→ conversation_manager.py
    │   └→ Groq API (.env)
    │
    └→ sdn_controller_v2.py
        ├→ os-ken framework
        ├→ intent_parser.py
        ├→ qos_manager.py
        └→ (OpenFlow switches)

Web Browser
    ├→ GET / → web/index.html
    ├→ GET /api/health → api_server_v3.py
    ├→ WebSocket → api_server_v3.py
    └→ POST /api/chat → conversation_manager.py
```

---

## Quick Reference

### Essential Files You'll Edit
1. **controller/api_server_v3.py** - API endpoints & WebSocket
2. **controller/sdn_controller_v2.py** - Network logic
3. **controller/conversation_manager.py** - LLM integration
4. **web/index.html** - Frontend UI
5. **requirements.txt** - Python dependencies
6. **config/controller.yaml** - Controller settings
7. **.env** - API keys & configuration (SECRET)

### Scripts You'll Run
- **./start_conversational.sh** - Main startup
- **./stop_all.sh** - Full shutdown
- **./start_complete.sh** - Complete deployment
- **python3 controller/launcher_v3.py** - Direct launch

### Ports & Services
- **8080** - Flask REST API + Web UI
- **6653** - OpenFlow Controller
- **localhost** - All services local development

### Key Dependencies
- **os-ken** - OpenFlow controller framework
- **flask** - REST API
- **groq** - LLM API
- **tailwindcss** - Frontend styling

---

**Document Version**: 1.0
**Last Updated**: 2025-11-02
**Maintained By**: Development Team
