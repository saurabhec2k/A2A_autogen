# Agent-to-Agent (A2A) Communication System

## Overview

This A2A (Agent-to-Agent) system implements a standardized protocol for autonomous agents to discover and communicate with each other over HTTP/REST APIs. The system consists of two main components: an **Agent Server** that provides AI capabilities and an **Agent Client** that can discover and interact with agent services.

## System Architecture

```
┌─────────────────┐       HTTP/REST API       ┌─────────────────┐
│   Agent Client  │ ────────────────────────► │   Agent Server  │
│  (agent_client) │                           │ (agent_server)  │
│                 │ ◄────────────────────────  │                 │
└─────────────────┘                           └─────────────────┘
       │                                              │
       │                                              │
   ┌───▼───┐                                     ┌────▼────┐
   │ HTTP  │                                     │  Flask  │
   │Request│                                     │   Web   │
   │Library│                                     │ Server  │
   └───────┘                                     └─────────┘
                                                      │
                                                 ┌────▼────┐
                                                 │  Math   │
                                                 │ Solver  │
                                                 │ Engine  │
                                                 └─────────┘
```

## Core Components

### 1. Agent Server (`agent_server.py`)

**Purpose**: Hosts an AI agent that can receive and process tasks from other agents.

**Technology Stack**:
- **Flask**: Web framework for HTTP API endpoints
- **Python**: Core programming language
- **JSON**: Data exchange format

**Key Features**:
- **Agent Discovery**: Exposes agent metadata via standardized endpoint
- **Task Processing**: Accepts and processes mathematical queries
- **Error Handling**: Robust error management with detailed responses
- **RESTful API**: Standard HTTP methods and status codes

#### Endpoints

##### 1. Agent Discovery Endpoint
```
GET /.well-known/agent.json
```
**Purpose**: Allows other agents to discover this agent's capabilities

**Response Format**:
```json
{
    "id": "math-agent-001",
    "name": "Math Solver Agent", 
    "capabilities": ["task:math.solve"],
    "protocols": ["a2a.v1"],
    "endpoints": {
        "submit_task": "/tasks"
    },
    "auth": {
        "type": "none"
    }
}
```

##### 2. Task Submission Endpoint
```
POST /tasks
```
**Purpose**: Receives and processes tasks from client agents

**Request Format**:
```json
{
    "id": "unique-task-id",
    "input": "What is 12 * 13?"
}
```

**Response Format** (Success):
```json
{
    "id": "unique-task-id",
    "status": "completed",
    "output": {
        "text": "12 * 13 = 156"
    }
}
```

**Response Format** (Error):
```json
{
    "id": "unique-task-id", 
    "status": "error",
    "error": "Error description"
}
```

#### Math Solver Engine

The server includes a simple math solver that can:
- Handle basic multiplication operations
- Parse natural language math queries
- Provide intelligent fallback responses
- Process expressions like "What is X * Y?"

### 2. Agent Client (`agent_client.py`)

**Purpose**: Discovers and communicates with agent servers to submit tasks and receive results.

**Technology Stack**:
- **Requests Library**: HTTP client for API communication
- **Python**: Core programming language
- **JSON**: Data parsing and serialization

**Key Features**:
- **Service Discovery**: Automatically discovers agent capabilities
- **Task Submission**: Sends tasks to remote agents
- **Error Handling**: Comprehensive error detection and reporting
- **Response Validation**: Validates JSON responses and handles malformed data

#### Core Functions

##### 1. `discover_agent_card(base_url)`
**Purpose**: Discovers an agent's capabilities and metadata

**Parameters**:
- `base_url`: The base URL of the agent server

**Returns**: Agent metadata as a Python dictionary

**Example Usage**:
```python
card = discover_agent_card("http://localhost:8000")
print(f"Found agent: {card['name']}")
```

##### 2. `submit_task(base_url, task_id, input_text)`
**Purpose**: Submits a task to an agent for processing

**Parameters**:
- `base_url`: The base URL of the agent server
- `task_id`: Unique identifier for the task
- `input_text`: The task content/question

**Returns**: Task result or error information

**Example Usage**:
```python
response = submit_task("http://localhost:8000", "task-123", "What is 5 * 7?")
print(f"Result: {response['output']['text']}")
```

## Protocol Specification

### A2A Protocol v1.0

This system implements a standardized Agent-to-Agent communication protocol:

#### 1. Service Discovery
- Agents expose metadata at `/.well-known/agent.json`
- Follows RFC 5785 well-known URIs standard
- Provides capability advertisement and endpoint mapping

#### 2. Task Communication
- RESTful HTTP/JSON based messaging
- Asynchronous task processing model
- Standardized request/response formats
- Unique task identification system

#### 3. Error Handling
- HTTP status codes for transport-level errors
- Application-level error responses in JSON format
- Graceful degradation and fallback mechanisms

## Setup and Installation

### Prerequisites
- Python 3.7 or higher
- Virtual environment (recommended)

### Installation Steps

1. **Create Virtual Environment**:
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
```

2. **Install Dependencies**:
```bash
pip install flask requests
```

3. **Optional: Install AutoGen (for advanced features)**:
```bash
pip install pyautogen
```

## Usage Examples

### Starting the System

1. **Start the Agent Server**:
```bash
python agent_server.py
```
Output:
```
* Running on http://127.0.0.1:8000
```

2. **Run the Agent Client**:
```bash
python agent_client.py
```
Output:
```
Discovered Agent: Math Solver Agent
Status Code: 200
Task Response: {'id': 'task-123', 'output': {'text': '12 * 13 = 156'}, 'status': 'completed'}
```

### Testing Individual Components

#### Test Agent Discovery
```bash
curl http://localhost:8000/.well-known/agent.json
```

#### Test Task Submission
```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"id": "test-123", "input": "What is 15 * 8?"}'
```

## Configuration Options

### Server Configuration
- **Port**: Default 8000 (configurable in `app.run(port=8000)`)
- **Host**: Default 127.0.0.1 (localhost only)
- **Debug Mode**: Disabled by default for security

### Client Configuration
- **Base URL**: Default `http://localhost:8000`
- **Timeout**: Uses requests library defaults
- **Retry Logic**: Built-in error handling

## Security Considerations

### Current Implementation
- **Authentication**: None (development only)
- **Authorization**: None
- **HTTPS**: Not implemented
- **Input Validation**: Basic sanitization

### Production Recommendations
1. **Enable HTTPS** for encrypted communication
2. **Implement API key authentication**
3. **Add request rate limiting**
4. **Validate and sanitize all inputs**
5. **Use production WSGI server** (not Flask development server)
6. **Implement proper logging and monitoring**

## Error Handling

### Client-Side Error Handling
The client handles multiple error scenarios:

1. **Network Errors**: Connection refused, timeouts
2. **HTTP Errors**: 4xx and 5xx status codes
3. **JSON Parse Errors**: Malformed response data
4. **Empty Responses**: Server returns no content

### Server-Side Error Handling
The server provides comprehensive error responses:

1. **Request Validation**: Malformed JSON requests
2. **Processing Errors**: Internal computation failures
3. **Exception Handling**: Unexpected runtime errors

## Extension Points

### Adding New Capabilities
1. **Extend Math Solver**: Add more mathematical operations
2. **Add New Endpoints**: Implement additional agent capabilities
3. **Integration**: Connect with actual AI/ML models
4. **Authentication**: Implement security mechanisms

### AutoGen Integration
```python
# Future enhancement example
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.models import OpenAIChatCompletionClient

# Configure with actual AI model
model_client = OpenAIChatCompletionClient(
    model="gpt-4",
    api_key="your-api-key"
)

assistant = AssistantAgent(
    name="MathAgent",
    model_client=model_client,
    system_message="You are a mathematical problem solver."
)
```

## Troubleshooting

### Common Issues

1. **"Module not found" errors**:
   - Solution: Install missing packages with `pip install <package>`

2. **Port already in use**:
   - Solution: Kill existing Python processes or use different port

3. **Connection refused**:
   - Solution: Ensure server is running before starting client

4. **JSON decode errors**:
   - Solution: Check server logs for internal errors

### Debug Mode
Enable Flask debug mode for development:
```python
app.run(port=8000, debug=True)
```

## Future Enhancements

1. **Multi-Agent Networks**: Support for agent mesh networks
2. **Advanced AI Integration**: Full AutoGen/LangChain integration
3. **Persistent Storage**: Database integration for task history
4. **WebSocket Support**: Real-time bidirectional communication
5. **Agent Registry**: Centralized agent discovery service
6. **Load Balancing**: Distribute tasks across multiple agent instances

## API Reference

### Data Types

#### AgentCard
```typescript
interface AgentCard {
    id: string;
    name: string;
    capabilities: string[];
    protocols: string[];
    endpoints: {
        submit_task: string;
    };
    auth: {
        type: string;
    };
}
```

#### TaskRequest
```typescript
interface TaskRequest {
    id: string;
    input: string;
}
```

#### TaskResponse
```typescript
interface TaskResponse {
    id: string;
    status: "completed" | "error";
    output?: {
        text: string;
    };
    error?: string;
}
```

## License and Legal

This is a demonstration/educational implementation of an Agent-to-Agent communication system. For production use, consider:
- Proper software licensing
- Security audits
- Compliance with data protection regulations
- Intellectual property considerations

---

**Last Updated**: September 4, 2025  
**Version**: 1.0  
**Authors**: A2A Development Team
