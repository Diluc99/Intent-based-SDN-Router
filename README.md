

\# Intent-Based SDN Controller



AI-powered network automation platform that translates conversational, natural-language requests into programmable OpenFlow network policies.



!\[Python](https://img.shields.io/badge/Python-3776AB?logo=python\&logoColor=white)

!\[Flask](https://img.shields.io/badge/Flask-000000?logo=flask)

!\[OpenFlow](https://img.shields.io/badge/OpenFlow-1.3-blue)

!\[SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite)

!\[Socket.IO](https://img.shields.io/badge/Socket.IO-010101?logo=socketdotio)

!\[LLaMA](https://img.shields.io/badge/LLaMA-3.3\_70B-purple)

!\[Status](https://img.shields.io/badge/Status-Research\_Prototype-orange)



\## Overview



Traditional network configuration requires administrators to manually translate business requirements into device-specific rules.



This project explores an alternative approach: using conversational AI to interpret network requirements, generate structured policies, and orchestrate network configuration through Software-Defined Networking (SDN).



The enterprise prototype combines an LLM-powered conversation manager, an OpenFlow controller, persistent policy history, flow verification and a real-time network monitoring dashboard.



\## Key Features



\- Natural-language network policy generation using LLaMA 3.3 70B through Groq.

\- Context-aware, multi-turn conversations.

\- Conversational policy proposals and confirmations.

\- OpenFlow 1.3 rule generation and deployment.

\- Persistent conversation and intent history using SQLite.

\- REST API and WebSocket integration.

\- Flow statistics and network monitoring.

\- Interactive network topology visualization.

\- HP Aruba multi-table pipeline integration.

\- Linux and Raspberry Pi deployment workflows.



\## Architecture



```mermaid

flowchart TD

&#x20;   A\[Network Administrator] --> B\[Web Dashboard]

&#x20;   B <-->|REST API and WebSockets| C\[Flask API Server]

&#x20;   C <-->|Conversation Context| D\[Conversation Manager]

&#x20;   D <-->|Inference| E\[Groq - LLaMA 3.3 70B]

&#x20;   C <--> F\[(SQLite Database)]

&#x20;   C --> G\[Enterprise SDN Controller]

&#x20;   G --> H\[OpenFlow 1.3 Switch]

&#x20;   H --> I\[Network Hosts]

&#x20;   H -->|Flow and Port Statistics| G

&#x20;   G -->|Monitoring and Verification| C

```



\## Technology Stack



| Layer | Technology |

|---|---|

| AI | LLaMA 3.3 70B, Groq API |

| Backend | Python, Flask |

| Network Controller | OS-Ken, OpenFlow 1.3 |

| Real-Time Communication | Socket.IO, Eventlet |

| Database | SQLite |

| Frontend | JavaScript, HTML, Tailwind CSS |

| Visualization | D3.js, Chart.js |

| Networking | Open vSwitch, HP Aruba |

| Deployment | Linux, Bash, Raspberry Pi |



\## Policy Capabilities



| Policy | Implementation Status |

|---|---|

| TCP/UDP access control | Implemented |

| Custom OpenFlow rules | Implemented |

| QoS prioritization | Experimental |

| Bandwidth limiting | Experimental |

| Application-level restrictions | Port-based prototype |

| Scheduled policies | Partial |

| VLAN isolation | Planned / placeholder |

| Load balancing | Planned / placeholder |

| Automatic flow verification | Initial implementation |



The system is a research prototype. Hardware compatibility and policy enforcement depend on switch capabilities and configuration.



\## Repository Structure



```text

controller/

&#x20;   api\_server\_v3.py

&#x20;   conversation\_manager.py

&#x20;   launcher\_v3.py

&#x20;   sdn\_controller\_v2.py

&#x20;   qos\_manager.py

&#x20;   generate\_traffic.py



web/

&#x20;   index.html

&#x20;   topology.html



config/

&#x20;   controller.yaml



scripts/

&#x20;   Network setup and cleanup utilities



test/

&#x20;   Connectivity and integration tests



start\_enterprise.sh

stop\_all.sh

requirements.txt

.env.example

DEVELOPMENT\_LOG.md

PROJECT\_STRUCTURE.md

```



Earlier controller versions and startup scripts are retained for development history.



\## Getting Started



\### Prerequisites



\- Linux environment

\- Python 3

\- OpenFlow 1.3-compatible switch or Open vSwitch test environment

\- Groq API key



\### Installation



```bash

git clone https://github.com/Diluc99/Intent-based-SDN-Router.git

cd Intent-based-SDN-Router



python3 -m venv venv

source venv/bin/activate

pip install -r requirements.txt



cp .env.example .env

```



Configure your Groq API key in `.env`.



\### Launch the Enterprise Controller



```bash

sudo PROJECT\_DIR="$PWD" bash start\_enterprise.sh

```



Run this only in an authorized, isolated networking environment.



| Service | Address |

|---|---|

| Web dashboard | http://localhost:8080 |

| Network topology | http://localhost:8080/topology |

| API health check | http://localhost:8080/api/health |

| OpenFlow controller | TCP port 6653 |



\## Example Network Intents



```text

Prioritize video conferencing traffic.



Restrict TCP traffic on port 445.



Limit network bandwidth to 50 Mbps.



Show the currently active network policies.

```



These examples demonstrate the conversational interface. Actual enforcement varies by policy type and network device.



\## API Reference



| Method | Endpoint | Purpose |

|---|---|---|

| GET | /api/health | Service health |

| POST | /api/chat | Process a conversational request |

| GET | /api/intents | List network intents |

| GET | /api/intents/history | Retrieve policy history |

| POST | /api/intents/{id}/verify | Request flow verification |

| GET | /api/flows | Inspect flow statistics |

| GET | /api/stats | Retrieve network metrics |

| GET | /api/stats/history | Retrieve historical metrics |

| GET | /api/topology | Retrieve network topology |



\## Data Persistence



The enterprise version maintains four SQLite tables:



\- `chat\_history` - Conversation records.

\- `intent\_history` - Network policy lifecycle.

\- `flow\_verification` - Flow verification records.

\- `network\_stats` - Historical network statistics.



\## Testing



The repository includes shell-based connectivity and integration tests using Open vSwitch, Linux network namespaces, ping and iperf3.



Some legacy tests require updates for the enterprise API.



\## Current Limitations



\- Authentication and role-based authorization are not yet implemented.

\- Policy confirmation currently relies on LLM instructions.

\- Multi-switch policy orchestration requires further development.

\- Flow verification and rollback require stronger correctness guarantees.

\- Some dashboard metrics are estimated or simulated.

\- VLAN isolation and load balancing are not fully implemented.



This project should not be deployed directly into production networks.



\## Roadmap



\- \[x] Conversational AI integration

\- \[x] OpenFlow controller implementation

\- \[x] Persistent SQLite history

\- \[x] Real-time monitoring dashboard

\- \[x] Network topology visualization

\- \[x] Initial enterprise policy handlers

\- \[ ] Deterministic policy validation and approval

\- \[ ] Reliable flow verification and rollback

\- \[ ] Authentication and role-based access

\- \[ ] Multi-switch orchestration

\- \[ ] Automated testing and CI/CD

\- \[ ] Performance benchmarking

\- \[ ] Production deployment hardening



\## Author



\*\*Shivam Kumar Jha\*\*



B.Tech Computer Science and Engineering (Data Science), SRM Institute of Science and Technology.



\- \[GitHub](https://github.com/Diluc99)

\- \[LinkedIn](https://www.linkedin.com/in/shivam-jhaa/)



