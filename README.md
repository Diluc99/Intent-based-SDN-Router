<div align="center">

# Intent-Based SDN Controller

**Conversational AI for programmable network infrastructure**

*From natural-language requirements to OpenFlow policies, with persistent history and network observability.*

[![Python](https://img.shields.io/badge/Python-3-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![OpenFlow](https://img.shields.io/badge/OpenFlow-1.3-087EA4?style=flat-square)](https://opennetworking.org/sdn-resources/openflow/)
[![OS-Ken](https://img.shields.io/badge/OS--Ken-Controller-4B5563?style=flat-square)](https://docs.openstack.org/os-ken/)
[![Flask](https://img.shields.io/badge/Flask-REST_API-18181B?style=flat-square&logo=flask)](https://flask.palletsprojects.com/)
[![LLM](https://img.shields.io/badge/Llama_3.3-70B-7C3AED?style=flat-square)](https://groq.com/)
[![SQLite](https://img.shields.io/badge/SQLite-Persistence-003B57?style=flat-square&logo=sqlite)](https://www.sqlite.org/)
[![Socket.IO](https://img.shields.io/badge/Socket.IO-Realtime-18181B?style=flat-square&logo=socketdotio)](https://socket.io/)
[![Status](https://img.shields.io/badge/Status-Research_Prototype-D97706?style=flat-square)](#engineering-status)

[Demo](#product-demo) · [Architecture](#system-architecture) · [Capabilities](#capabilities) · [Quickstart](#quickstart) · [API](#api-reference) · [Roadmap](#roadmap)

</div>

---

## Product demo

<p align="center">
  <img src="assets/screenshots/dashboard.webp" alt="SDN conversational dashboard with persistent history and network metrics" width="100%">
</p>

<p align="center"><em>The main conversational dashboard — chat history, policy requests, and network status indicators.</em></p>

> Screenshots are from development demonstrations of the interface. Displayed policy status and network metrics are illustrative and do not independently establish traffic enforcement or benchmark performance.

<details>
<summary><strong>Explore the policy conversation and active intents</strong></summary>

### Conversational policy proposal

![Conversational policy proposal and confirmation example](assets/screenshots/policy-conversation.webp)

The assistant presents a proposed schedule-based restriction and invites conversational confirmation. This illustrates the interaction workflow, not verified schedule enforcement.

### Active intents

![Active network intents table](assets/screenshots/active-intents.webp)

The intents view lists generated policy records, priorities and status. A UI status alone does not prove that the switch enforced the policy.

</details>

<details open>
<summary><strong>Explore topology and performance monitoring</strong></summary>

### Network topology

![SDN network topology showing a controller, switch and hosts](assets/screenshots/network-topology.webp)

D3.js visualization of the controller, switch and host relationships in a development demonstration.

### Network performance

![Dashboard charts for throughput, latency, packet loss and active flows](assets/screenshots/performance-monitor.webp)

Chart.js time-series views of throughput, latency, packet loss and active flows. Some values are simulated or estimated in the current implementation; these screenshots are not benchmark results.

</details>

---

## The problem

Network administrators routinely translate business requirements into low-level configuration rules. That process is manual, device-dependent and difficult to audit.

**Intent-Based SDN Controller** explores a more intuitive control plane: administrators express what they want the network to do, a conversational LLM proposes a structured intent, and an SDN controller translates supported intents into OpenFlow operations.

The project combines **agentic AI, backend engineering and software-defined networking** in one end-to-end research prototype. It is designed for controlled network experimentation, including an Open vSwitch lab and an HP Aruba switch integration path.

| Traditional configuration | Intent-based workflow |
| :--- | :--- |
| Device-specific commands | Natural-language policy requests |
| Separate configuration and inspection tools | Integrated chat, flows and monitoring dashboard |
| Manual session notes | Persistent conversation and policy records |
| Manual flow inspection | Initial automated verification workflow |

## System architecture

```mermaid
flowchart TB
    U["Network administrator"] <--> UI["Web dashboard<br/>JavaScript · Tailwind CSS"]
    UI <-->|REST + Socket.IO| API["Flask API · :8080"]
    API <--> CM["Conversation manager"]
    CM <-->|Context + structured JSON| LLM["Groq API<br/>Llama 3.3 70B"]
    API <--> DB[("SQLite<br/>History · verification · metrics")]
    API -->|Supported intents| C["Enterprise SDN controller<br/>OS-Ken"]
    C -->|FlowMod · MeterMod| SW["OpenFlow 1.3 data plane<br/>Aruba / Open vSwitch"]
    SW -->|Flow and port statistics| C
    C -->|Status and telemetry| API
    SW <-->|Traffic| H["Network hosts"]

    classDef user fill:#E0F2FE,stroke:#0284C7,color:#0C4A6E;
    classDef service fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A;
    classDef ai fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95;
    classDef data fill:#FEF3C7,stroke:#D97706,color:#78350F;
    classDef network fill:#D1FAE5,stroke:#059669,color:#064E3B;
    class U,UI user;
    class API,C service;
    class CM,LLM ai;
    class DB data;
    class SW,H network;
```

### From intent to network policy

```mermaid
sequenceDiagram
    actor A as Administrator
    participant W as Flask API
    participant L as Conversation Manager / LLM
    participant C as SDN Controller
    participant S as OpenFlow Switch
    participant D as SQLite

    A->>W: Natural-language policy request
    W->>D: Save user message
    W->>L: Message + conversation context
    L-->>W: Structured proposal
    W-->>A: Proposed configuration
    A->>W: Conversational confirmation
    W->>L: Confirm request in context
    L-->>W: Apply action + intent
    W->>D: Record intent
    W->>C: Dispatch policy
    C->>S: Send OpenFlow operations
    S-->>C: Flow statistics (periodic)
    C-->>W: Controller status
    W->>D: Attempt verification and persist results
    W-->>A: Status / verification update
```

> [!NOTE]
> The proposal-confirmation sequence is currently guided by the LLM prompt, not a server-enforced approval boundary. OpenFlow messages being sent does not by itself prove that the intended traffic behavior was enforced.

## Capabilities

<table>
<tr>
<td width="50%" valign="top">

### Conversational control
- Multi-turn LLM conversations
- Structured JSON intent generation
- Configuration proposals and explanations
- Per-session conversational context

</td>
<td width="50%" valign="top">

### Programmable networking
- OpenFlow 1.3 control plane
- TCP/UDP flow rule generation
- QoS and meter-based experiments
- Aruba multi-table pipeline adaptations

</td>
</tr>
<tr>
<td width="50%" valign="top">

### Persistent state
- SQLite conversation history
- Policy lifecycle records
- Flow verification records
- Historical network statistics

</td>
<td width="50%" valign="top">

### Network observability
- WebSocket status notifications
- Flow and port statistics
- Interactive topology visualization
- Throughput, latency and loss dashboard

</td>
</tr>
</table>

### Dashboard

The main web interface combines conversational network configuration, intent inspection and flow monitoring. A dedicated topology view uses D3.js and Chart.js to visualize network devices and performance.

| Interface | What to explore |
| :--- | :--- |
| **Conversation** | Natural-language requests, contextual responses and persisted chat |
| **Intents** | Policy records, verification controls and status |
| **Flows** | OpenFlow rule and traffic-counter inspection |
| **Topology** | Network devices, learned hosts and time-series charts |

View the [product demo](#product-demo) for screenshots of these interfaces.

### Engineering status

| Capability | Status | Scope |
| :--- | :---: | :--- |
| Conversational intent generation | Implemented | Groq-backed structured responses |
| TCP/UDP policy rules | Implemented | OpenFlow rule construction and dispatch |
| Persistent chat and intent history | Implemented | Local SQLite storage |
| Flow and port monitoring | Implemented | Periodic controller statistics |
| Automatic verification | Prototype | Priority-based matching; needs exact rule correlation |
| QoS prioritization | Prototype | Queue actions; hardware queue configuration required |
| Rate limiting | Prototype | OpenFlow meters; currently broad traffic matching |
| Application restrictions | Prototype | Port-based, not application-aware traffic classification |
| Scheduled policies | Partial | Scheduler exists; activation and removal need hardening |
| Aruba pipeline support | Partial | Table 100 adaptations in selected paths |
| VLAN isolation | Placeholder | Mapping exists; complete VLAN enforcement not implemented |
| Load balancing / failover | Placeholder | No complete multipath implementation |

**Status describes the inspected source implementation, not a certified hardware test or production-readiness claim.**

## Technology stack

| Layer | Implementation |
| :--- | :--- |
| AI inference | Groq API · Llama 3.3 70B (configurable model) |
| Application backend | Python · Flask · Flask-CORS |
| SDN control plane | OS-Ken · OpenFlow 1.3 |
| Real-time communication | Flask-SocketIO · Eventlet |
| Data persistence | SQLite |
| Web UI | HTML · JavaScript · Tailwind CSS |
| Network visualization | D3.js · Chart.js |
| Test infrastructure | Open vSwitch · Linux network namespaces · ping · iperf3 |
| Deployment | Linux · Bash · Raspberry Pi-oriented workflows |

## Quickstart

> [!CAUTION]
> This research prototype can modify network traffic. Run it only on an isolated, authorized test network. The API currently has no authentication or role-based access control. Do not expose ports 8080 or 6653 to untrusted networks.

### 1. Prerequisites

- Linux host with Python 3, virtual environment support, Bash, curl and sudo
- Groq API credentials and connectivity to the configured model
- OpenFlow 1.3-capable test switch or an isolated Open vSwitch environment
- Internet access for the dashboard's CDN-hosted frontend dependencies

### 2. Install dependencies

```bash
git clone https://github.com/Diluc99/Intent-based-SDN-Router.git
cd Intent-based-SDN-Router

python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt

cp .env.example .env
```

Configure the local `.env` file:

```dotenv
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
USE_LLM=true
MAX_CHAT_HISTORY=50
CONVERSATION_TIMEOUT=300
API_PORT=8080
```

Never commit your real API key. The current launcher uses port 8080 regardless of the `API_PORT` setting.

### 3. Start the enterprise controller

From the repository root, using a directory path without spaces (the current shell launcher assumes this):

```bash
sudo PROJECT_DIR="$PWD" bash start_enterprise.sh
```

The startup script initializes the API and controller, checks service availability, and creates local logs and database directories as needed.

| Service | Local endpoint |
| :--- | :--- |
| Web dashboard | [http://localhost:8080](http://localhost:8080) |
| Topology view | [http://localhost:8080/topology](http://localhost:8080/topology) |
| API health | [http://localhost:8080/api/health](http://localhost:8080/api/health) |
| OpenFlow listener | TCP 6653 |

Configure your authorized lab switch to connect to the controller using OpenFlow 1.3. The included network setup and cleanup scripts manage Open vSwitch test infrastructure; review them before running them with elevated privileges.

> The current dashboard assumes the API is on localhost:8080. Use a browser on the controller host or a suitable local tunnel for remote lab access.

### 4. Explore the conversational interface

Start with a read-only question:

```text
What types of network policies can this controller configure?
```

In an isolated test lab, try supported policy proposals such as prioritizing video-conferencing traffic or restricting a test service. Review the generated policy and inspect the resulting switch flows independently.

### 5. Stop the controller

```bash
sudo pkill -f launcher_v3.py
```

Stopping the controller does not guarantee removal of switch-resident rules. Inspect and restore the lab's configuration after experiments.

## API reference

Base URL: `http://localhost:8080/api`

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `GET` | `/health` | API and controller registration status |
| `POST` | `/chat` | Process a conversational message |
| `GET` | `/chat/history/{user_id}` | Retrieve persisted chat history |
| `DELETE` | `/chat/clear/{user_id}` | Clear chat history |
| `GET` | `/intents` | List controller and historical intents |
| `GET` | `/intents/history` | Retrieve policy history |
| `POST` | `/intents/{id}/verify` | Attempt flow verification |
| `GET` | `/flows` | Inspect reported flow information |
| `GET` | `/stats` | Retrieve network metrics |
| `GET` | `/stats/history` | Retrieve stored statistics |
| `GET` | `/topology` | Retrieve topology data |

The current deletion endpoint is intentionally omitted from the quick reference because controller intent IDs and the API's numeric deletion route are inconsistent.

<details>
<summary><strong>Example: query the local health endpoint</strong></summary>

```bash
curl http://localhost:8080/api/health
```

The response includes a service status, timestamp, controller-registration indicator, LLM status and database indicator. It is a basic health report, not a guarantee of a connected switch or successful policy deployment.

</details>

<details>
<summary><strong>Example: send a conversational request</strong></summary>

```bash
curl -X POST http://localhost:8080/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"user_id":"lab-demo","message":"Describe the available policy types."}'
```

The assistant response may include a structured intent and an action field. Treat model output as untrusted input.

</details>

### Real-time events

The Socket.IO interface delivers status events including `intent_updated`, `intent_deleted` and `intent_verified`. The dashboard also polls the API for network metrics.

## Persistence and telemetry

The enterprise API initializes its SQLite database at `data/sdn_history.db`.

| Table | Responsibility |
| :--- | :--- |
| `chat_history` | Conversation messages, roles and related intent data |
| `intent_history` | Policy metadata, lifecycle status and timestamps |
| `flow_verification` | Verification observations and flow counters |
| `network_stats` | Bounded historical network statistics |

The database and runtime logs are excluded from source control. Persistent history is not equivalent to restoring installed rules after a controller restart.

The telemetry pipeline collects OpenFlow flow and port counters. Throughput can fall back to generated values, while latency is estimated. These are prototype dashboard indicators, not validated network-performance measurements.

## Repository layout

```text
Intent-based-SDN-Router/
├── controller/
│   ├── launcher_v3.py          # Service orchestration
│   ├── api_server_v3.py        # REST, Socket.IO and SQLite
│   ├── conversation_manager.py # LLM context and intent generation
│   ├── sdn_controller_v2.py    # Enterprise OpenFlow controller
│   ├── qos_manager.py          # OVS QoS utilities
│   └── generate_traffic.py     # Traffic generation utility
├── web/
│   ├── index.html              # Main conversational dashboard
│   └── topology.html           # Topology and performance view
├── assets/
│   └── screenshots/          # README demonstration images
├── config/
│   └── controller.yaml         # Controller configuration (legacy/current references)
├── scripts/                   # Lab setup and cleanup utilities
├── test/                      # Shell-based connectivity and integration tests
├── start_enterprise.sh        # Enterprise startup workflow
├── requirements.txt
├── .env.example
├── DEVELOPMENT_LOG.md
├── PROJECT_STRUCTURE.md
└── README.md
```

For the active enterprise path, start with **launcher_v3.py → api_server_v3.py → conversation_manager.py → sdn_controller_v2.py**. Older implementations and launch scripts remain in the repository for historical reference.

## Testing and engineering validation

The repository contains connectivity and integration test utilities based on Linux network namespaces, Open vSwitch, ping and iperf3.

The legacy test scripts target some earlier endpoints and ports. They need to be updated before treating them as a reproducible enterprise acceptance suite.

A stronger validation suite would check:

- Intent schema validation and policy conflict detection
- Exact flow matches, actions, table IDs and cookies
- OpenFlow error handling and switch acknowledgements
- Before/after packet delivery and bandwidth behavior
- Policy removal and controller restart behavior
- Latency and throughput under measured workloads

## Roadmap

- [x] OpenFlow control plane and rule construction
- [x] Conversational AI integration
- [x] REST API and real-time dashboard
- [x] Persistent history and initial verification
- [x] Enterprise policy handlers and Aruba adaptation prototype
- [ ] Deterministic intent validation and human approval
- [ ] Consistent intent identifiers and policy lifecycle
- [ ] Exact flow verification, rollback and reconciliation
- [ ] Complete VLAN, scheduling and rate-limit enforcement
- [ ] Authentication, authorization and audit controls
- [ ] Multi-switch policy orchestration and failover
- [ ] Automated tests, CI and reproducible benchmarks
- [ ] Separate measured metrics from simulated telemetry

---

<div align="center">

### About the author

**Shivam Kumar Jha**  
B.Tech · Computer Science and Engineering (Data Science)  
SRM Institute of Science and Technology · Class of 2028

[![GitHub](https://img.shields.io/badge/GitHub-Diluc99-18181B?style=flat-square&logo=github)](https://github.com/Diluc99)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Shivam_Jha-0A66C2?style=flat-square&logo=linkedin)](https://www.linkedin.com/in/shivam-jhaa/)

*Built to explore the intersection of AI, network automation and systems engineering.*

</div>
