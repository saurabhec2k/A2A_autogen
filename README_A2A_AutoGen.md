# A2A AutoGen Protocol Integration

This implementation provides a complete integration of the A2A (Agent-to-Agent) protocol with Microsoft's AutoGen framework, enabling seamless communication between autonomous AI agents.

## 🚀 Features

- **Full A2A Protocol Support**: Complete implementation of A2A discovery, task submission, and communication
- **AutoGen Integration**: Built on top of AutoGen Core and AgentChat frameworks
- **Multiple Agent Types**: Math agents, assistant agents, and custom agents
- **Backward Compatibility**: Supports legacy API formats while providing modern A2A capabilities
- **Async/Await Support**: Full asynchronous operation for scalable agent networks
- **Extensible Architecture**: Easy to add new agent types and capabilities
- **Production Ready**: Comprehensive error handling, validation, and logging

## 📁 File Structure

```
A2A/
├── a2a_protocol.py           # Core A2A protocol definitions
├── a2a_autogen_agent.py      # A2A-capable AutoGen agents
├── a2a_server_autogen.py     # Flask server hosting A2A agents
├── a2a_client_autogen.py     # Advanced A2A client
├── example_a2a_autogen.py    # Usage examples
├── agent_server.py           # Legacy server (for comparison)
├── agent_client.py           # Legacy client (for comparison)
└── README_A2A_AutoGen.md     # This file
```

## 🛠️ Installation

1. **Ensure you have the virtual environment activated**:
```bash
.venv\Scripts\activate  # Windows
```

2. **Required packages are already installed**:
- `autogen-agentchat`
- `autogen-core`
- `flask`
- `requests`

## 🎯 Quick Start

### 1. Start the A2A Server

```bash
python a2a_server_autogen.py
```

This will start a server on `http://localhost:8000` with multiple agents loaded.

### 2. Test with the Advanced Client

```bash
python a2a_client_autogen.py
```

### 3. Run Examples

```bash
python example_a2a_autogen.py
```

## 📚 Core Components

### 1. A2A Protocol (`a2a_protocol.py`)

Defines the standard A2A communication protocol:

```python
from a2a_protocol import A2AAgentCard, A2AMessage, A2ATaskRequest

# Create an agent card
card = A2AAgentCard(
    id="my-agent",
    name="My Agent",
    capabilities=["task:math.solve"],
    protocols=["a2a.v1"],
    endpoints={"submit_task": "/tasks"},
    auth={"type": "none"}
)

# Create a task request
task = A2ATaskRequest(
    task_id="task-123",
    task_type="math.solve",
    input_data="What is 25 * 8?"
)
```

### 2. A2A AutoGen Agents (`a2a_autogen_agent.py`)

AutoGen agents with A2A capabilities:

```python
from a2a_autogen_agent import A2AAgentFactory

# Create a math agent
math_agent = A2AAgentFactory.create_math_agent()

# Create an assistant agent
assistant = A2AAgentFactory.create_assistant_agent(
    agent_id="assistant-001",
    name="My Assistant",
    system_message="You are a helpful AI assistant."
)

# Create a custom agent
custom_agent = A2AAgentFactory.create_custom_agent(
    agent_id="custom-001",
    name="Custom Agent",
    capabilities=["task:custom.process"]
)
```

### 3. A2A Server (`a2a_server_autogen.py`)

Flask server hosting multiple A2A agents:

```python
from a2a_server_autogen import A2AAutoGenServer
from a2a_autogen_agent import A2AAgentFactory

# Create server
server = A2AAutoGenServer(port=8000)

# Add agents
math_agent = A2AAgentFactory.create_math_agent()
assistant_agent = A2AAgentFactory.create_assistant_agent(
    agent_id="assistant-001",
    name="General Assistant"
)

server.add_agent(math_agent)
server.add_agent(assistant_agent)

# Run server
server.run()
```

### 4. A2A Client (`a2a_client_autogen.py`)

Advanced client for agent communication:

```python
from a2a_client_autogen import A2AAutoGenClient
from a2a_protocol import A2ATaskRequest

# Create client
client = A2AAutoGenClient("http://localhost:8000")

# Discover agents
agents = client.discover_agents()

# Submit task using legacy format
result = client.submit_task_legacy("task-123", "What is 15 * 7?")

# Submit task using A2A format
task = A2ATaskRequest(
    task_id="a2a-task",
    task_type="math.solve",
    input_data="Calculate 20 * 5"
)
agent_id = next(iter(agents.keys()))
response = client.submit_task_to_agent(agent_id, task)

# Auto-route task to best agent
auto_result = client.discover_and_submit_task(
    "What is 12 * 12?", 
    "task:math.solve"
)
```

## 🔧 API Endpoints

### Discovery Endpoints

- `GET /.well-known/agent.json` - Discover agents
- `GET /agents` - List all agents
- `GET /agents/{agent_id}/card` - Get specific agent info

### Task Endpoints

- `POST /tasks` - Submit task (legacy format)
- `POST /agents/{agent_id}/tasks` - Submit task to specific agent
- `POST /a2a/message` - Send full A2A protocol message

### Utility Endpoints

- `GET /health` - Health check

## 🏗️ Custom Agent Development

### Creating a Custom Agent

```python
from a2a_autogen_agent import A2ACapableAgent
from a2a_protocol import A2ATaskRequest, A2ATaskResponse

class CustomTextAgent(A2ACapableAgent):
    def __init__(self):
        super().__init__(
            agent_id="text-processor",
            name="Text Processing Agent",
            capabilities=["task:text.process", "task:text.analyze"]
        )
        
        # Register custom handlers
        self.register_task_handler("text.uppercase", self._uppercase_handler)
        self.register_task_handler("text.reverse", self._reverse_handler)
    
    async def _execute_task_default(self, task_request: A2ATaskRequest) -> A2ATaskResponse:
        # Default processing for unhandled task types
        return A2ATaskResponse(
            task_id=task_request.task_id,
            status="completed",
            output_data=f"Processed: {task_request.input_data}"
        )
    
    def _uppercase_handler(self, task_request: A2ATaskRequest) -> A2ATaskResponse:
        text = str(task_request.input_data).upper()
        return A2ATaskResponse(
            task_id=task_request.task_id,
            status="completed",
            output_data={"uppercase": text}
        )
    
    def _reverse_handler(self, task_request: A2ATaskRequest) -> A2ATaskResponse:
        text = str(task_request.input_data)[::-1]
        return A2ATaskResponse(
            task_id=task_request.task_id,
            status="completed",
            output_data={"reversed": text}
        )

# Use the custom agent
custom_agent = CustomTextAgent()
```

### Adding to Server

```python
from a2a_server_autogen import A2AAutoGenServer

server = A2AAutoGenServer()
server.add_agent(custom_agent)
server.run()
```

## 🔄 A2A vs Legacy Comparison

### Legacy Format (Backward Compatible)
```json
{
  "id": "task-123",
  "input": "What is 5 * 7?"
}
```

### A2A Format (Enhanced)
```json
{
  "task_id": "task-123",
  "task_type": "math.solve",
  "input_data": "What is 5 * 7?",
  "parameters": {"precision": "high"},
  "priority": 1,
  "timeout": 30
}
```

## 🌐 Network Architecture

```
┌─────────────────┐    A2A Protocol    ┌─────────────────┐
│   A2A Client    │ ←───────────────→  │   A2A Server    │
│                 │                    │                 │
│ - Discovery     │                    │ - Agent Manager │
│ - Task Routing  │                    │ - Task Router   │
│ - Response      │                    │ - Protocol Impl │
│   Handling      │                    │                 │
└─────────────────┘                    └─────────────────┘
                                               │
                                               ├─ Math Agent
                                               ├─ Assistant Agent
                                               └─ Custom Agents
```

## 🚀 Advanced Features

### 1. Agent Discovery with Capabilities

```python
# Find agents with specific capabilities
math_agents = [
    agent for agent in client.discovered_agents.values()
    if "task:math.solve" in agent.capabilities
]
```

### 2. Task Prioritization

```python
# High priority task
urgent_task = A2ATaskRequest(
    task_id="urgent-calc",
    task_type="math.solve",
    input_data="Critical calculation: 999 * 888",
    priority=10  # Higher priority
)
```

### 3. Async Agent Networks

```python
# Multiple agents processing simultaneously
tasks = [
    client.submit_task_to_agent(agent_id, task1),
    client.submit_task_to_agent(agent_id, task2),
    client.submit_task_to_agent(agent_id, task3)
]

results = await asyncio.gather(*tasks)
```

### 4. Custom Discovery Handlers

```python
def on_discovery(message):
    print(f"Agent discovered by: {message.sender_id}")
    # Log, analyze, or respond to discovery

agent.register_discovery_handler(on_discovery)
```

## 🧪 Testing

Run the examples to test the implementation:

```bash
# Test direct agent usage (no server needed)
python -c "
import asyncio
from example_a2a_autogen import example_direct_agent_usage
asyncio.run(example_direct_agent_usage())
"

# Test custom agents
python -c "
from example_a2a_autogen import example_custom_agent
example_custom_agent()
"
```

## 🔧 Configuration

### Server Configuration

```python
# Custom server configuration
server = A2AAutoGenServer(
    host="0.0.0.0",  # Listen on all interfaces
    port=8080        # Custom port
)
```

### Client Configuration

```python
# Custom client configuration
client = A2AAutoGenClient(
    base_url="http://remote-server:8080"
)
client.timeout = 60  # Custom timeout
```

## 🛡️ Security Considerations

### Current Implementation
- Basic HTTP communication
- No authentication (development mode)
- No encryption

### Production Recommendations
1. **Enable HTTPS** with proper certificates
2. **Implement authentication** (API keys, OAuth)
3. **Add input validation** and sanitization
4. **Use rate limiting** to prevent abuse
5. **Implement logging** and monitoring
6. **Network security** (firewalls, VPNs)

## 🚀 Scaling and Production

### Horizontal Scaling
```python
# Multiple server instances
servers = [
    A2AAutoGenServer(port=8000),
    A2AAutoGenServer(port=8001),
    A2AAutoGenServer(port=8002)
]

# Load balancer configuration needed
```

### Agent Clustering
```python
# Specialized agent clusters
math_cluster = [math_agent1, math_agent2, math_agent3]
text_cluster = [text_agent1, text_agent2]

for agent in math_cluster:
    math_server.add_agent(agent)
```

## 🤝 Integration with Existing AutoGen

This implementation provides:

1. **Compatibility**: Works alongside existing AutoGen agents
2. **Migration Path**: Legacy APIs supported during transition
3. **Enhancement**: Adds network communication to AutoGen agents
4. **Standards**: Follows A2A protocol specifications

## 📈 Future Enhancements

1. **Model Client Integration**: Full AutoGen model client support
2. **WebSocket Support**: Real-time bidirectional communication
3. **Agent Mesh Networks**: Peer-to-peer agent discovery
4. **Persistent Storage**: Task history and agent state
5. **Advanced Routing**: Load balancing and failover
6. **Monitoring Dashboard**: Agent performance and health monitoring

## 📝 License

This implementation is for educational and development purposes. For production use, ensure proper licensing and security measures.

---

**Last Updated**: September 4, 2025  
**A2A Protocol Version**: 1.0  
**AutoGen Compatibility**: autogen-core 0.7.4, autogen-agentchat 0.7.4

## 🔧 AutoGen-AgentChat Implementation

The **autogen-agentchat** integration is implemented in the following files:

### 1. Full AutoGen Integration (`a2a_autogen_full_integration.py`)
- **A2AAutoGenWrapper**: Wraps real AutoGen agents with A2A capabilities
- **A2AAutoGenFactory**: Creates A2A-wrapped AutoGen agents
- Supports **AssistantAgent**, **UserProxyAgent**, **CodeExecutorAgent**

### 2. Complete Example (`example_autogen_agentchat_integration.py`)
- **Real AutoGen Agent Creation**: Uses `AssistantAgent` with model clients
- **OpenAI Integration**: Shows how to configure `OpenAIChatCompletionClient`
- **Specialized Agents**: Math and coding agents with AutoGen backend

### 3. Usage Examples

#### Creating Real AutoGen Agents with A2A:
```python
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.models import OpenAIChatCompletionClient
from a2a_autogen_full_integration import A2AAutoGenWrapper

# Create model client
model_client = OpenAIChatCompletionClient(
    model="gpt-4",
    api_key="your-openai-api-key"
)

# Create AutoGen AssistantAgent
autogen_agent = AssistantAgent(
    name="Math Expert",
    model_client=model_client,
    system_message="You are a mathematical problem solver."
)

# Wrap with A2A capabilities
a2a_agent = A2AAutoGenWrapper(
    autogen_agent=autogen_agent,
    agent_id="autogen-math-001",
    capabilities=["task:math.solve", "task:text.generate"]
)

# Now the agent supports both AutoGen and A2A protocols
```

#### Factory Pattern for AutoGen Agents:
```python
from a2a_autogen_full_integration import A2AAutoGenFactory

# Create with model client
math_agent = A2AAutoGenFactory.create_assistant_agent(
    agent_id="math-specialist",
    name="Math Specialist",
    system_message="Expert in mathematical problem solving",
    model_client=your_model_client,
    capabilities=["task:math.solve"]
)

# Create without model client (mock mode)
demo_agent = A2AAutoGenFactory.create_assistant_agent(
    agent_id="demo-assistant",
    name="Demo Assistant", 
    system_message="Helpful AI assistant",
    model_client=None  # Will use mock responses
)
```

### 4. Server Integration
The AutoGen agents integrate seamlessly with the A2A server:

```python
from a2a_server_autogen import A2AAutoGenServer
from example_autogen_agentchat_integration import create_math_autogen_agent

server = A2AAutoGenServer(port=8001)

# Add AutoGen-powered agents
math_agent = create_math_autogen_agent(model_client)
server.add_agent(math_agent)

server.run()
```

### 5. Testing AutoGen Integration
```bash
# Test AutoGen AgentChat integration
python example_autogen_agentchat_integration.py

# Run AutoGen-powered server
python example_autogen_agentchat_integration.py server
```
