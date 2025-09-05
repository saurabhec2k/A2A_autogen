# A2A-AutoGen Integration System Documentation

## Table of Contents
1. [Overview](#overview)
2. [System Architecture](#system-architecture)
3. [Installation and Setup](#installation-and-setup)
4. [Core Components](#core-components)
5. [Agent Types and Capabilities](#agent-types-and-capabilities)
6. [API Reference](#api-reference)
7. [Usage Examples](#usage-examples)
8. [Testing Guide](#testing-guide)
9. [Deployment](#deployment)
10. [Troubleshooting](#troubleshooting)

## Overview

The A2A-AutoGen Integration System combines the standardized Agent-to-Agent (A2A) protocol with Microsoft's AutoGen framework to create a powerful, interoperable AI agent ecosystem. This system enables seamless communication between specialized AI agents while leveraging AutoGen's advanced conversation and reasoning capabilities.

### Key Features
- **Standardized Communication**: A2A protocol ensures consistent agent-to-agent messaging
- **AutoGen Integration**: Full support for AutoGen's AssistantAgent and model clients
- **Specialized Agents**: Pre-built math and coding specialists
- **Dual-Mode Operation**: Works with or without OpenAI API keys (mock vs. real responses)
- **REST API Server**: HTTP endpoints for web-based agent interaction
- **Extensible Design**: Easy to add new agent types and capabilities

### Version Information
- **A2A Protocol**: v1.0
- **AutoGen Core**: 0.7.4
- **AutoGen AgentChat**: 0.7.4
- **Python**: 3.13+

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    A2A-AutoGen System                      │
├─────────────────────────────────────────────────────────────┤
│  Client Layer (HTTP/REST)                                  │
│  ├── A2AAutoGenClient                                      │
│  └── Web Browser/Postman                                   │
├─────────────────────────────────────────────────────────────┤
│  Server Layer (Flask)                                      │
│  ├── A2AAutoGenServer                                      │
│  ├── Route Handlers (/tasks, /discovery, /health)         │
│  └── Agent Management                                      │
├─────────────────────────────────────────────────────────────┤
│  Agent Layer (A2A Protocol)                               │
│  ├── A2AAutoGenWrapper                                     │
│  ├── Task Handlers                                         │
│  └── Message Processing                                    │
├─────────────────────────────────────────────────────────────┤
│  AutoGen Layer                                             │
│  ├── AssistantAgent                                        │
│  ├── Model Clients (OpenAI, Azure, etc.)                  │
│  └── Conversation Management                               │
├─────────────────────────────────────────────────────────────┤
│  Foundation Layer                                          │
│  ├── A2A Protocol (Messages, Cards, Validation)           │
│  └── HTTP Transport                                        │
└─────────────────────────────────────────────────────────────┘
```

## Installation and Setup

### Prerequisites
- Python 3.13 or higher
- Virtual environment (recommended)
- OpenAI API key (optional, for real AI responses)

### Installation Steps

1. **Create Virtual Environment**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

2. **Install Dependencies**
```powershell
pip install flask requests pyautogen
# Or install specific AutoGen packages:
pip install autogen-core autogen-agentchat
```

3. **Set Environment Variables (Optional)**
```powershell
$env:OPENAI_API_KEY = "your-api-key-here"
```

4. **Verify Installation**
```powershell
python -c "import autogen_agentchat; print('AutoGen available')"
```

## Core Components

### 1. A2A Protocol Foundation (`a2a_protocol.py`)

**Purpose**: Defines the standardized communication protocol between agents.

**Key Classes**:
- `A2AAgentCard`: Agent metadata and capabilities
- `A2AMessage`: Standard message format
- `A2ATaskRequest/Response`: Task execution protocol
- `A2AMessageFactory`: Message creation utilities

**Example Agent Card**:
```python
{
    "id": "autogen-math-specialist",
    "name": "AutoGen Math Specialist",
    "version": "1.0.0",
    "description": "Mathematical problem-solving assistant",
    "capabilities": ["text_generation", "reasoning", "math_solver"],
    "protocols": ["A2A-v1.0"],
    "endpoints": {
        "base_url": "http://localhost:8001",
        "tasks": "/tasks",
        "discovery": "/.well-known/agent.json"
    }
}
```

### 2. AutoGen Integration Layer (`a2a_autogen_full_integration.py`)

**Purpose**: Bridges A2A protocol with AutoGen framework.

**Key Classes**:
- `A2AAutoGenWrapper`: Wraps AutoGen agents with A2A capabilities
- `A2AAutoGenFactory`: Creates standardized AutoGen-A2A agents

**Wrapper Functionality**:
- Message format conversion (A2A ↔ AutoGen)
- Task routing and handling
- Capability management
- Error handling and logging

### 3. Specialized Agent Examples (`example_autogen_agentchat_integration.py`)

**Purpose**: Demonstrates real-world AutoGen-A2A integration patterns.

**Key Functions**:
- `create_math_autogen_agent()`: Math specialist with custom handlers
- `create_coding_autogen_agent()`: Code analysis and review specialist
- `create_real_autogen_assistant()`: General-purpose assistant

### 4. Server Infrastructure (`a2a_server_autogen.py`)

**Purpose**: HTTP server hosting multiple A2A agents.

**Features**:
- Multi-agent hosting
- REST API endpoints
- Health monitoring
- Agent discovery
- Error handling

### 5. Client SDK (`a2a_client_agent._capabilities.extend([
    A2ACapability.CODE_EXECUTION.value,
    "task:code.review",
    "task:code.debug", 
    "task:code.generate"
])autogen.py`)

**Purpose**: Advanced client for interacting with A2A agents.

**Capabilities**:
- Agent discovery
- Task submission
- Response handling
- Connection management

## Agent Types and Capabilities

### Math Specialist Agent

**Capabilities**:
- Arithmetic calculations
- Algebraic problem solving
- Geometry and trigonometry
- Statistical analysis
- Step-by-step explanations

**Task Types**:
- `math.solve`: General math problem solving
- `math.calculate`: Direct calculations
- `math.explain`: Mathematical concept explanations

**Example Usage**:
```python
task_request = A2ATaskRequest(
    task_id="math-001",
    task_type="math.solve",
    input_data="What is the area of a circle with radius 5?",
    parameters={"show_work": True}
)
```

### Coding Specialist Agent

**Capabilities**:
- Code review and debugging
- Algorithm design
- Best practices guidance
- Multi-language support
- Architecture recommendations

**Task Types**:
- `code.analyze`: Code analysis and review
- `code.review`: Detailed code review
- `code.debug`: Debugging assistance

**Example Usage**:
```python
task_request = A2ATaskRequest(
    task_id="code-001",
    task_type="code.review",
    input_data="def fibonacci(n): return n if n <= 1 else fibonacci(n-1) + fibonacci(n-2)",
    parameters={"language": "python"}
)
```

### General Assistant Agent

**Capabilities**:
- General knowledge questions
- Text processing
- Reasoning tasks
- Multi-domain assistance

**Task Types**:
- `general.query`: General questions
- `text.process`: Text analysis
- `reasoning.solve`: Logic problems

## API Reference

### Server Endpoints

#### 1. Agent Discovery
```
GET /.well-known/agent.json
```
**Response**: Agent card with capabilities and endpoints

#### 2. Task Submission
```
POST /tasks
Content-Type: application/json

{
    "task_id": "unique-id",
    "task_type": "math.solve",
    "input_data": "2 + 2",
    "parameters": {}
}
```

#### 3. Health Check
```
GET /health
```
**Response**: Server status and agent availability

#### 4. Agent List
```
GET /agents
```
**Response**: List of available agents and their capabilities

### Browser Access Guide

When your A2A AutoGen Server is running on `127.0.0.1:8001`, you can access the agents directly through your web browser using these URLs:

#### Quick Access URLs
- **Server Health**: http://127.0.0.1:8001/health
- **Agent Discovery**: http://127.0.0.1:8001/.well-known/agent.json
- **All Agents List**: http://127.0.0.1:8001/agents

#### Step-by-Step Browser Instructions

1. **Check Server Status**
   - Open: http://127.0.0.1:8001/health
   - Should show server status and active agents

2. **View Available Agents**
   - Open: http://127.0.0.1:8001/agents
   - Shows list of all registered agents with their capabilities

3. **Get Agent Details**
   - Open: http://127.0.0.1:8001/.well-known/agent.json
   - Shows detailed agent card information

4. **Submit Tasks (requires tools like Postman or curl)**
   - URL: http://127.0.0.1:8001/tasks
   - Method: POST
   - Content-Type: application/json
   - Body example:
   ```json
   {
       "task_id": "browser-test-001",
       "task_type": "math.solve",
       "input_data": "What is 15 * 25?",
       "parameters": {}
   }
   ```

#### Using Browser Developer Tools for Task Submission

If you want to submit tasks directly from the browser:

1. Open http://127.0.0.1:8001/health
2. Press F12 to open Developer Tools
3. Go to Console tab
4. Paste and run this JavaScript:

```javascript
// Submit a math task
fetch('http://127.0.0.1:8001/tasks', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    body: JSON.stringify({
        task_id: 'browser-math-' + Date.now(),
        task_type: 'math.solve',
        input_data: 'Calculate 45 * 67',
        parameters: {}
    })
})
.then(response => response.json())
.then(data => console.log('Response:', data))
.catch(error => console.error('Error:', error));
```

#### Browser-Compatible HTML Test Page

Create a simple HTML file to interact with your agents:

```html
<!DOCTYPE html>
<html>
<head>
    <title>A2A Agent Browser Interface</title>
</head>
<body>
    <h1>A2A AutoGen Agents</h1>
    <div id="status"></div>
    <div id="agents"></div>
    
    <h2>Test Agent</h2>
    <input type="text" id="mathInput" placeholder="Enter math problem" value="5 * 8">
    <button onclick="testMathAgent()">Solve Math Problem</button>
    <div id="result"></div>

    <script>
        // Load agent status
        fetch('http://127.0.0.1:8001/health')
            .then(r => r.json())
            .then(data => {
                document.getElementById('status').innerHTML = 
                    '<h2>Server Status: ' + data.status + '</h2>';
            });

        // Load available agents
        fetch('http://127.0.0.1:8001/agents')
            .then(r => r.json())
            .then(data => {
                document.getElementById('agents').innerHTML = 
                    '<h2>Available Agents:</h2><pre>' + 
                    JSON.stringify(data, null, 2) + '</pre>';
            });

        // Test math agent
        function testMathAgent() {
            const input = document.getElementById('mathInput').value;
            fetch('http://127.0.0.1:8001/tasks', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    task_id: 'web-test-' + Date.now(),
                    task_type: 'math.solve',
                    input_data: input,
                    parameters: {}
                })
            })
            .then(r => r.json())
            .then(data => {
                document.getElementById('result').innerHTML = 
                    '<h3>Result:</h3><pre>' + 
                    JSON.stringify(data, null, 2) + '</pre>';
            });
        }
    </script>
</body>
</html>
```

Save this as `test_agents.html` and open it in your browser while the server is running.

### A2A Message Format

#### Task Request Message
```json
{
    "message_id": "msg-123",
    "sender_id": "client-001",
    "receiver_id": "autogen-math-specialist",
    "timestamp": "2025-09-05T10:30:00Z",
    "message_type": "task_request",
    "payload": {
        "task_request": {
            "task_id": "task-456",
            "task_type": "math.solve",
            "input_data": "Calculate 45 * 67",
            "parameters": {"show_work": true}
        }
    }
}
```

#### Task Response Message
```json
{
    "message_id": "msg-124",
    "sender_id": "autogen-math-specialist",
    "receiver_id": "client-001",
    "timestamp": "2025-09-05T10:30:05Z",
    "message_type": "task_response",
    "payload": {
        "response": {
            "task_id": "task-456",
            "status": "completed",
            "output_data": {
                "calculation": "45 × 67 = 3015",
                "method": "direct_calculation",
                "confidence": "high"
            }
        }
    }
}
```

## Usage Examples

### 1. Running the Test Suite
```powershell
# Test AutoGen integration
python example_autogen_agentchat_integration.py

# Test with server mode
python example_autogen_agentchat_integration.py server
```

### 2. Starting the Server
```python
from a2a_server_autogen import A2AAutoGenServer
from example_autogen_agentchat_integration import create_math_autogen_agent

# Create server
server = A2AAutoGenServer(port=8001)

# Add agents
math_agent = create_math_autogen_agent()
server.add_agent(math_agent)

# Start server
server.run()
```

### 3. Client Interaction
```python
from a2a_client_autogen import A2AAutoGenClient

# Create client
client = A2AAutoGenClient()

# Discover agents
agents = await client.discover_agents("http://localhost:8001")

# Submit task
result = await client.submit_task(
    agent_url="http://localhost:8001",
    task_type="math.solve",
    input_data="What is 15% of 240?",
    task_id="calc-001"
)

print(result)
```

### 4. Custom Agent Creation
```python
def create_custom_agent(model_client=None):
    """Create a custom specialized agent"""
    
    system_message = "You are a specialized assistant for..."
    
    agent = create_real_autogen_assistant(
        agent_id="custom-agent",
        name="Custom Specialist",
        system_message=system_message,
        model_client=model_client
    )
    
    # Add custom capabilities
    agent._capabilities.append("custom.specialty")
    
    # Add custom task handler
    def custom_handler(task_request):
        # Custom logic here
        return A2ATaskResponse(
            task_id=task_request.task_id,
            status="completed",
            output_data={"result": "custom processing complete"}
        )
    
    agent.register_task_handler("custom.process", custom_handler)
    
    return agent
```

## Testing Guide

### 1. Unit Tests
```powershell
# Test A2A protocol
python -m pytest test_a2a_protocol.py

# Test AutoGen integration
python -m pytest test_autogen_integration.py
```

### 2. Integration Tests
```powershell
# Run comprehensive integration test
python example_autogen_agentchat_integration.py
```

### 3. Server Testing
```powershell
# Start server
python example_autogen_agentchat_integration.py server

# Test with curl (in another terminal)
curl http://localhost:8001/.well-known/agent.json
curl -X POST http://localhost:8001/tasks -H "Content-Type: application/json" -d '{"task_type":"math.solve","input_data":"2+2","task_id":"test"}'
```

### 4. Performance Testing
```python
import asyncio
import time

async def performance_test():
    # Test multiple concurrent requests
    tasks = []
    for i in range(10):
        task = client.submit_task(
            agent_url="http://localhost:8001",
            task_type="math.solve",
            input_data=f"Calculate {i} * {i+1}",
            task_id=f"perf-{i}"
        )
        tasks.append(task)
    
    start_time = time.time()
    results = await asyncio.gather(*tasks)
    end_time = time.time()
    
    print(f"Processed {len(results)} tasks in {end_time - start_time:.2f} seconds")
```

## Deployment

### 1. Production Server Setup
```python
# production_server.py
from a2a_server_autogen import A2AAutoGenServer
import os

def create_production_server():
    # Configure with production settings
    server = A2AAutoGenServer(
        host="0.0.0.0",  # Accept external connections
        port=int(os.getenv("PORT", 8001)),
        debug=False
    )
    
    # Add authentication middleware
    @server.app.before_request
    def authenticate():
        # Add your authentication logic
        pass
    
    # Add production agents
    model_client = create_openai_model_client()
    
    agents = [
        create_math_autogen_agent(model_client),
        create_coding_autogen_agent(model_client),
        create_real_autogen_assistant(
            "production-assistant",
            "Production Assistant",
            "You are a production-ready AI assistant.",
            model_client
        )
    ]
    
    for agent in agents:
        if agent:
            server.add_agent(agent)
    
    return server

if __name__ == "__main__":
    server = create_production_server()
    server.run()
```

### 2. Docker Deployment
```dockerfile
# Dockerfile
FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

ENV PORT=8001
EXPOSE 8001

CMD ["python", "production_server.py"]
```

### 3. Environment Configuration
```bash
# .env file
OPENAI_API_KEY=your-openai-api-key
PORT=8001
HOST=0.0.0.0
DEBUG=false
LOG_LEVEL=INFO
```

## Troubleshooting

### Common Issues

#### 1. "JSONDecodeError: Expecting value: line 1 column 1"
**Cause**: Server returning 500 error instead of JSON
**Solution**: Check server logs, verify AutoGen configuration

#### 2. "autogen-agentchat not fully available"
**Cause**: Missing AutoGen installation
**Solution**: 
```powershell
pip install autogen-core autogen-agentchat
```

#### 3. "No OpenAI API key provided"
**Cause**: Missing API key configuration
**Solution**: 
```powershell
$env:OPENAI_API_KEY = "your-key-here"
```

#### 4. Agent not responding to tasks
**Cause**: Task handler not registered or incorrect task_type
**Solution**: Verify task handler registration and supported task types

#### 5. Server startup fails
**Cause**: Port already in use or permission issues
**Solution**: 
```powershell
# Check port usage
netstat -an | findstr :8001

# Use different port
python example_autogen_agentchat_integration.py server --port 8002
```

### Debug Mode

Enable debug logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Or in server
server = A2AAutoGenServer(port=8001, debug=True)
```

### Health Checks

Monitor system health:
```python
async def health_check():
    try:
        response = await client.get("http://localhost:8001/health")
        print(f"Server status: {response['status']}")
        print(f"Active agents: {response['agents']}")
    except Exception as e:
        print(f"Health check failed: {e}")
```

## Advanced Configuration

### Custom Model Clients
```python
# Azure OpenAI
from autogen_agentchat.models import AzureOpenAIChatCompletionClient

def create_azure_client():
    return AzureOpenAIChatCompletionClient(
        azure_endpoint="https://your-resource.openai.azure.com/",
        api_key="your-azure-key",
        api_version="2024-02-15-preview",
        model="gpt-4"
    )

# Custom model client
class CustomModelClient:
    async def create_chat_completion(self, messages, **kwargs):
        # Your custom model logic
        return {"choices": [{"message": {"content": "Custom response"}}]}
```

### Load Balancing
```python
class LoadBalancedA2AServer:
    def __init__(self):
        self.agents = {}
        self.load_stats = {}
    
    def add_agent(self, agent, max_concurrent=5):
        agent_id = agent.get_agent_card().id
        self.agents[agent_id] = {
            "agent": agent,
            "max_concurrent": max_concurrent,
            "current_load": 0
        }
    
    async def route_task(self, task_request):
        # Find least loaded agent with required capability
        best_agent = None
        min_load = float('inf')
        
        for agent_id, agent_info in self.agents.items():
            if agent_info["current_load"] < min_load:
                min_load = agent_info["current_load"]
                best_agent = agent_info["agent"]
        
        return await best_agent.handle_task(task_request)
```

### Monitoring and Metrics
```python
import time
from collections import defaultdict

class AgentMetrics:
    def __init__(self):
        self.task_counts = defaultdict(int)
        self.response_times = defaultdict(list)
        self.error_counts = defaultdict(int)
    
    def record_task(self, agent_id, task_type, duration, success=True):
        self.task_counts[agent_id] += 1
        self.response_times[agent_id].append(duration)
        if not success:
            self.error_counts[agent_id] += 1
    
    def get_stats(self, agent_id):
        return {
            "total_tasks": self.task_counts[agent_id],
            "avg_response_time": sum(self.response_times[agent_id]) / len(self.response_times[agent_id]),
            "error_rate": self.error_counts[agent_id] / self.task_counts[agent_id]
        }
```

## Conclusion

The A2A-AutoGen Integration System provides a powerful foundation for building interoperable AI agent networks. By combining the standardization of the A2A protocol with the advanced capabilities of AutoGen, developers can create sophisticated multi-agent systems that are both powerful and maintainable.

### Next Steps
1. Explore custom agent specializations
2. Implement production monitoring
3. Add security and authentication
4. Scale with container orchestration
5. Integrate with additional model providers

### Resources
- [AutoGen Documentation](https://microsoft.github.io/autogen/)
- [A2A Protocol Specification](./a2a_protocol.py)
- [Example Implementations](./example_autogen_agentchat_integration.py)
- [Server Configuration](./a2a_server_autogen.py)

---
*Generated by A2A-AutoGen Integration System v1.0*
*Last Updated: September 5, 2025*
