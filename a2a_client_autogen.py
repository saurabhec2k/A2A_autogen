# a2a_client_autogen.py
"""
A2A AutoGen Client Implementation
Advanced client for discovering and communicating with A2A-capable AutoGen agents.
"""
import asyncio
import json
import requests
from typing import Dict, Any, List, Optional, Union
import time

from a2a_protocol import (
    A2AMessage, A2AMessageType, A2AMessageFactory, A2AProtocolValidator,
    A2ATaskRequest, A2ATaskResponse, A2AAgentCard
)

class A2AAutoGenClient:
    """Advanced A2A client for AutoGen agent communication"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip('/')
        self.discovered_agents: Dict[str, A2AAgentCard] = {}
        self.session = requests.Session()
        self.timeout = 30
        
    def discover_agents(self) -> Dict[str, A2AAgentCard]:
        """Discover all available agents"""
        try:
            # Try new discovery endpoint first
            response = self._make_request("GET", "/.well-known/agent.json")
            
            if response.status_code == 200:
                data = response.json()
                
                # Handle single agent response
                if "id" in data and "name" in data:
                    card = A2AAgentCard.from_dict(data)
                    self.discovered_agents[card.id] = card
                
                # Handle multiple agents response
                elif "agents" in data:
                    for agent_data in data["agents"]:
                        card = A2AAgentCard.from_dict(agent_data)
                        self.discovered_agents[card.id] = card
                
                print(f"Discovered {len(self.discovered_agents)} agents:")
                for agent_id, card in self.discovered_agents.items():
                    print(f"  - {agent_id}: {card.name} (capabilities: {card.capabilities})")
                
                return self.discovered_agents
            
        except Exception as e:
            print(f"Discovery failed: {e}")
            
        return {}
    
    def get_agent_info(self, agent_id: str) -> Optional[A2AAgentCard]:
        """Get detailed info for a specific agent"""
        try:
            response = self._make_request("GET", f"/agents/{agent_id}/card")
            if response.status_code == 200:
                return A2AAgentCard.from_dict(response.json())
        except Exception as e:
            print(f"Failed to get agent info for {agent_id}: {e}")
        return None
    
    def list_agents(self) -> List[Dict[str, Any]]:
        """List all available agents with their status"""
        try:
            response = self._make_request("GET", "/agents")
            if response.status_code == 200:
                return response.json().get("agents", [])
        except Exception as e:
            print(f"Failed to list agents: {e}")
        return []
    
    def submit_task_legacy(self, task_id: str, input_text: str) -> Dict[str, Any]:
        """Submit task using legacy format (backward compatibility)"""
        try:
            payload = {
                "id": task_id,
                "input": input_text
            }
            
            response = self._make_request("POST", "/tasks", json=payload)
            
            print(f"Status Code: {response.status_code}")
            print(f"Response Text: '{response.text}'")
            
            if response.status_code != 200:
                print(f"Server returned error status: {response.status_code}")
                return {"error": f"Server error: {response.status_code}"}
            
            if not response.text.strip():
                print("Server returned empty response")
                return {"error": "Empty response from server"}
            
            try:
                return response.json()
            except requests.exceptions.JSONDecodeError as e:
                print(f"Failed to parse JSON: {e}")
                return {"error": "Invalid JSON response", "raw_response": response.text}
                
        except Exception as e:
            return {"error": f"Request failed: {str(e)}"}
    
    def submit_task_to_agent(self, agent_id: str, task_request: A2ATaskRequest) -> A2ATaskResponse:
        """Submit task to specific agent using A2A format"""
        try:
            payload = {
                "task_id": task_request.task_id,
                "task_type": task_request.task_type,
                "input_data": task_request.input_data,
                "parameters": task_request.parameters,
                "priority": task_request.priority,
                "timeout": task_request.timeout,
                "sender_id": "a2a_client"
            }
            
            response = self._make_request("POST", f"/agents/{agent_id}/tasks", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                return A2ATaskResponse(
                    task_id=data["task_id"],
                    status=data["status"],
                    output_data=data["output_data"],
                    error_message=data.get("error_message"),
                    execution_time=data.get("execution_time")
                )
            else:
                return A2ATaskResponse(
                    task_id=task_request.task_id,
                    status="failed",
                    output_data=None,
                    error_message=f"HTTP {response.status_code}: {response.text}"
                )
                
        except Exception as e:
            return A2ATaskResponse(
                task_id=task_request.task_id,
                status="failed",
                output_data=None,
                error_message=str(e)
            )
    
    def send_a2a_message(self, message: A2AMessage) -> Optional[A2AMessage]:
        """Send full A2A protocol message"""
        try:
            response = self._make_request("POST", "/a2a/message", json=message.to_dict())
            
            if response.status_code == 200:
                response_data = response.json()
                if "id" in response_data and "type" in response_data:
                    return A2AMessage.from_dict(response_data)
                else:
                    print("Message processed successfully")
                    return None
            else:
                print(f"A2A message failed: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            print(f"Failed to send A2A message: {e}")
            return None
    
    def discover_and_submit_task(self, input_text: str, preferred_capability: str = None) -> Dict[str, Any]:
        """Discover agents and submit task to the best match"""
        # Discover agents if not already done
        if not self.discovered_agents:
            self.discover_agents()
        
        if not self.discovered_agents:
            return {"error": "No agents discovered"}
        
        # Find best agent for the task
        target_agent = None
        
        if preferred_capability:
            # Look for agent with specific capability
            for agent_id, card in self.discovered_agents.items():
                if preferred_capability in card.capabilities:
                    target_agent = agent_id
                    break
        
        if not target_agent:
            # Use first available agent
            target_agent = next(iter(self.discovered_agents.keys()))
        
        # Submit task
        task_request = A2ATaskRequest(
            task_id=f"task-{int(time.time() * 1000)}",
            task_type="general",
            input_data=input_text
        )
        
        response = self.submit_task_to_agent(target_agent, task_request)
        
        return {
            "agent_id": target_agent,
            "agent_name": self.discovered_agents[target_agent].name,
            "task_response": response.to_dict()
        }
    
    def health_check(self) -> Dict[str, Any]:
        """Check server health"""
        try:
            response = self._make_request("GET", "/health")
            if response.status_code == 200:
                return response.json()
            else:
                return {"status": "unhealthy", "error": f"HTTP {response.status_code}"}
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> requests.Response:
        """Make HTTP request with proper error handling"""
        url = f"{self.base_url}{endpoint}"
        kwargs.setdefault('timeout', self.timeout)
        
        if method.upper() == "GET":
            return self.session.get(url, **kwargs)
        elif method.upper() == "POST":
            return self.session.post(url, **kwargs)
        else:
            raise ValueError(f"Unsupported HTTP method: {method}")

# Utility functions for easy usage
def quick_discover(base_url: str = "http://localhost:8000") -> Dict[str, A2AAgentCard]:
    """Quick agent discovery"""
    client = A2AAutoGenClient(base_url)
    return client.discover_agents()

def quick_task(input_text: str, base_url: str = "http://localhost:8000", capability: str = None) -> Dict[str, Any]:
    """Quick task submission"""
    client = A2AAutoGenClient(base_url)
    return client.discover_and_submit_task(input_text, capability)

def quick_math_task(math_problem: str, base_url: str = "http://localhost:8000") -> Dict[str, Any]:
    """Quick math task submission"""
    return quick_task(math_problem, base_url, "task:math.solve")

# Example usage and testing
if __name__ == "__main__":
    # Create client
    client = A2AAutoGenClient("http://localhost:8000")
    
    print("=== A2A AutoGen Client Demo ===\n")
    
    # Health check
    print("1. Health Check:")
    health = client.health_check()
    print(f"Server health: {health}\n")
    
    # Discover agents
    print("2. Agent Discovery:")
    agents = client.discover_agents()
    print()
    
    if agents:
        # Test legacy format
        print("3. Legacy Task Submission:")
        legacy_response = client.submit_task_legacy("test-123", "What is 15 * 8?")
        print(f"Legacy response: {legacy_response}\n")
        
        # Test A2A format
        print("4. A2A Task Submission:")
        task_request = A2ATaskRequest(
            task_id="a2a-test-456",
            task_type="math.solve",
            input_data="What is 25 * 4?",
            parameters={"precision": "high"}
        )
        
        # Get first agent
        first_agent_id = next(iter(agents.keys()))
        a2a_response = client.submit_task_to_agent(first_agent_id, task_request)
        print(f"A2A response: {a2a_response.to_dict()}\n")
        
        # Test discovery and auto-routing
        print("5. Auto-routed Task:")
        auto_response = client.discover_and_submit_task("What is 7 * 9?", "task:math.solve")
        print(f"Auto-routed response: {auto_response}\n")
    
    else:
        print("No agents discovered. Make sure the A2A server is running.")
