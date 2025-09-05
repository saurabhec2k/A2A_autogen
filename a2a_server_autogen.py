# a2a_server_autogen.py
"""
A2A AutoGen Server Implementation
Flask server that hosts A2A-capable AutoGen agents with full protocol support.
"""
import asyncio
import json
from flask import Flask, jsonify, request
from flask_cors import CORS
from typing import Dict, Any, Optional

from a2a_protocol import (
    A2AMessage, A2AMessageType, A2AMessageFactory, A2AProtocolValidator,
    A2ATaskRequest, A2AAgentCard
)
from a2a_autogen_agent import A2ACapableAgent, A2AAgentFactory

class A2AAutoGenServer:
    """Flask server hosting A2A-capable AutoGen agents"""
    
    def __init__(self, host: str = "127.0.0.1", port: int = 8000):
        self.app = Flask(__name__)
        
        # Enable CORS for all domains and all routes
        try:
            CORS(self.app)
        except:
            # If flask-cors is not available, add manual CORS headers
            @self.app.after_request
            def after_request(response):
                response.headers.add('Access-Control-Allow-Origin', '*')
                response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
                response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
                return response
        
        self.host = host
        self.port = port
        self.agents: Dict[str, A2ACapableAgent] = {}
        self.setup_routes()
        
    def setup_routes(self):
        """Setup Flask routes for A2A protocol"""
        
        @self.app.route("/.well-known/agent.json", methods=["GET"])
        def agent_discovery():
            """Agent discovery endpoint - returns primary agent or agent list"""
            try:
                if len(self.agents) == 0:
                    return jsonify({"error": "No agents available"}), 404
                
                # If only one agent, return its card directly
                if len(self.agents) == 1:
                    agent = next(iter(self.agents.values()))
                    return jsonify(agent.get_agent_card().to_dict())
                
                # Multiple agents - return list
                agent_cards = []
                for agent in self.agents.values():
                    agent_cards.append(agent.get_agent_card().to_dict())
                
                return jsonify({
                    "agents": agent_cards,
                    "count": len(agent_cards),
                    "primary": agent_cards[0]["id"] if agent_cards else None
                })
                
            except Exception as e:
                return jsonify({"error": f"Discovery failed: {str(e)}"}), 500
        
        @self.app.route("/agents", methods=["GET"])
        def list_agents():
            """List all available agents"""
            try:
                agents_info = []
                for agent_id, agent in self.agents.items():
                    card = agent.get_agent_card()
                    agents_info.append({
                        "id": agent_id,
                        "name": card.name,
                        "capabilities": card.capabilities,
                        "status": "active"
                    })
                
                return jsonify({
                    "agents": agents_info,
                    "count": len(agents_info)
                })
                
            except Exception as e:
                return jsonify({"error": str(e)}), 500
        
        @self.app.route("/agents/<agent_id>/card", methods=["GET"])
        def get_agent_card(agent_id: str):
            """Get specific agent's card"""
            try:
                if agent_id not in self.agents:
                    return jsonify({"error": f"Agent {agent_id} not found"}), 404
                
                agent = self.agents[agent_id]
                return jsonify(agent.get_agent_card().to_dict())
                
            except Exception as e:
                return jsonify({"error": str(e)}), 500
        
        @self.app.route("/tasks", methods=["POST"])
        def handle_task():
            """Handle A2A task requests (legacy format)"""
            return asyncio.run(self._handle_task_request())
        
        @self.app.route("/agents/<agent_id>/tasks", methods=["POST"])
        def handle_agent_task(agent_id: str):
            """Handle task for specific agent"""
            return asyncio.run(self._handle_agent_task_request(agent_id))
        
        @self.app.route("/a2a/message", methods=["POST"])
        def handle_a2a_message():
            """Handle full A2A protocol messages"""
            return asyncio.run(self._handle_a2a_message())
        
        @self.app.route("/health", methods=["GET"])
        def health_check():
            """Health check endpoint"""
            return jsonify({
                "status": "healthy",
                "agents_count": len(self.agents),
                "protocol_version": "a2a.v1"
            })
    
    async def _handle_task_request(self) -> tuple:
        """Handle legacy task format"""
        try:
            data = request.json
            if not data:
                return jsonify({"error": "No JSON data provided"}), 400
            
            # Convert legacy format to A2A format
            task_id = data.get("id", "unknown")
            input_data = data.get("input", "")
            
            # Use first available agent if no specific agent requested
            if not self.agents:
                return jsonify({"error": "No agents available"}), 503
            
            agent = next(iter(self.agents.values()))
            
            # Create A2A task request
            task_request = A2ATaskRequest(
                task_id=task_id,
                task_type="general",
                input_data=input_data
            )
            
            # Create A2A message
            message = A2AMessageFactory.create_task_request(
                sender_id="legacy_client",
                receiver_id=agent.get_agent_card().id,
                task_request=task_request
            )
            
            # Process with agent
            response_message = await agent.handle_a2a_message(message)
            
            if response_message.type == A2AMessageType.ERROR:
                return jsonify({
                    "id": task_id,
                    "status": "error",
                    "error": response_message.payload["error"]
                }), 500
            
            # Convert back to legacy format
            task_response = response_message.payload["response"]
            
            return jsonify({
                "id": task_id,
                "status": task_response["status"],
                "output": {
                    "text": str(task_response["output_data"])
                }
            })
            
        except Exception as e:
            return jsonify({
                "id": data.get("id", "unknown") if 'data' in locals() else "unknown",
                "status": "error",
                "error": str(e)
            }), 500
    
    async def _handle_agent_task_request(self, agent_id: str) -> tuple:
        """Handle task for specific agent"""
        try:
            if agent_id not in self.agents:
                return jsonify({"error": f"Agent {agent_id} not found"}), 404
            
            data = request.json
            if not data:
                return jsonify({"error": "No JSON data provided"}), 400
            
            agent = self.agents[agent_id]
            
            # Create A2A task request
            task_request = A2ATaskRequest(
                task_id=data.get("task_id", f"task-{int(asyncio.get_event_loop().time())}"),
                task_type=data.get("task_type", "general"),
                input_data=data.get("input_data", ""),
                parameters=data.get("parameters", {}),
                priority=data.get("priority", 0),
                timeout=data.get("timeout")
            )
            
            # Create A2A message
            message = A2AMessageFactory.create_task_request(
                sender_id=data.get("sender_id", "client"),
                receiver_id=agent_id,
                task_request=task_request
            )
            
            # Process with agent
            response_message = await agent.handle_a2a_message(message)
            
            if response_message.type == A2AMessageType.ERROR:
                return jsonify({
                    "error": response_message.payload["error"],
                    "message_id": response_message.id
                }), 500
            
            # Return A2A format response
            return jsonify(response_message.payload["response"])
            
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    async def _handle_a2a_message(self) -> tuple:
        """Handle full A2A protocol messages"""
        try:
            data = request.json
            if not data:
                return jsonify({"error": "No JSON data provided"}), 400
            
            # Validate message format
            if not A2AProtocolValidator.validate_message(data):
                return jsonify({"error": "Invalid A2A message format"}), 400
            
            # Parse A2A message
            message = A2AMessage.from_dict(data)
            
            # Route to appropriate agent
            if message.receiver_id == "*":
                # Broadcast message - use first agent
                if not self.agents:
                    return jsonify({"error": "No agents available"}), 503
                agent = next(iter(self.agents.values()))
            else:
                if message.receiver_id not in self.agents:
                    return jsonify({"error": f"Agent {message.receiver_id} not found"}), 404
                agent = self.agents[message.receiver_id]
            
            # Process message
            response_message = await agent.handle_a2a_message(message)
            
            if response_message:
                return jsonify(response_message.to_dict())
            else:
                return jsonify({"message": "Message processed successfully"})
            
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    def add_agent(self, agent: A2ACapableAgent) -> None:
        """Add an agent to the server"""
        agent_id = agent.get_agent_card().id
        self.agents[agent_id] = agent
        print(f"Added agent: {agent_id} ({agent.get_agent_card().name})")
    
    def remove_agent(self, agent_id: str) -> bool:
        """Remove an agent from the server"""
        if agent_id in self.agents:
            del self.agents[agent_id]
            print(f"Removed agent: {agent_id}")
            return True
        return False
    
    def run(self, debug: bool = False):
        """Run the A2A server"""
        print(f"Starting A2A AutoGen Server on {self.host}:{self.port}")
        print(f"Loaded agents: {list(self.agents.keys())}")
        self.app.run(host=self.host, port=self.port, debug=debug)

# Example usage and main entry point
if __name__ == "__main__":
    # Create server
    server = A2AAutoGenServer()
    
    # Create and add agents
    math_agent = A2AAgentFactory.create_math_agent()
    assistant_agent = A2AAgentFactory.create_assistant_agent(
        agent_id="assistant-001",
        name="General Assistant",
        system_message="You are a helpful AI assistant."
    )
    
    server.add_agent(math_agent)
    server.add_agent(assistant_agent)
    
    # Run server
    server.run(debug=False)
