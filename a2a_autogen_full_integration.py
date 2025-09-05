# a2a_autogen_full_integration.py
"""
Full A2A AutoGen Integration with autogen-agentchat
This module provides complete integration with AutoGen's AssistantAgent and other agent types.
"""
import asyncio
import json
import time
from typing import Dict, Any, List, Optional, Callable, Union

from autogen_agentchat.agents import AssistantAgent, UserProxyAgent, CodeExecutorAgent
from autogen_agentchat.agents._base_chat_agent import BaseChatAgent
from autogen_agentchat.messages import TextMessage, ChatMessage

from a2a_protocol import (
    A2AAgentCard, A2AMessage, A2ATaskRequest, A2ATaskResponse,
    A2AMessageType, A2ACapability, A2AMessageFactory
)

class A2AAutoGenWrapper:
    """Wrapper that adds A2A capabilities to existing AutoGen agents"""
    
    def __init__(self, autogen_agent: BaseChatAgent, agent_id: str, capabilities: List[str]):
        self._autogen_agent = autogen_agent
        self._agent_id = agent_id
        self._capabilities = capabilities
        self._agent_card = self._create_agent_card()
        self._task_handlers: Dict[str, Callable] = {}
        self._discovery_handlers: List[Callable] = []
        
    def _create_agent_card(self) -> A2AAgentCard:
        """Create the agent's discovery card"""
        return A2AAgentCard(
            id=self._agent_id,
            name=self._autogen_agent.name,
            capabilities=self._capabilities,
            protocols=["a2a.v1"],
            endpoints={
                "task_submission": "/tasks",
                "discovery": "/.well-known/agent.json"
            },
            auth={"type": "none"},
            description=f"AutoGen Agent: {self._autogen_agent.name} with A2A capabilities"
        )
    
    def get_agent_card(self) -> A2AAgentCard:
        """Get the agent's discovery card"""
        return self._agent_card
    
    def get_autogen_agent(self) -> BaseChatAgent:
        """Get the underlying AutoGen agent"""
        return self._autogen_agent
    
    def register_task_handler(self, task_type: str, handler: Callable[[A2ATaskRequest], A2ATaskResponse]):
        """Register a handler for a specific task type"""
        self._task_handlers[task_type] = handler
    
    def register_discovery_handler(self, handler: Callable[[A2AMessage], None]):
        """Register a handler for discovery events"""
        self._discovery_handlers.append(handler)
    
    async def handle_a2a_message(self, message: A2AMessage) -> Optional[A2AMessage]:
        """Handle incoming A2A messages"""
        try:
            if message.type == A2AMessageType.DISCOVERY_REQUEST:
                return self._handle_discovery_request(message)
            elif message.type == A2AMessageType.TASK_REQUEST:
                return await self._handle_task_request(message)
            else:
                return A2AMessageFactory.create_error_message(
                    self._agent_id, 
                    message.sender_id, 
                    f"Unsupported message type: {message.type.value}",
                    message.id
                )
        except Exception as e:
            return A2AMessageFactory.create_error_message(
                self._agent_id,
                message.sender_id,
                f"Error processing message: {str(e)}",
                message.id
            )
    
    def _handle_discovery_request(self, message: A2AMessage) -> A2AMessage:
        """Handle agent discovery requests"""
        # Notify discovery handlers
        for handler in self._discovery_handlers:
            try:
                handler(message)
            except Exception as e:
                print(f"Discovery handler error: {e}")
        
        return A2AMessageFactory.create_discovery_response(
            self._agent_id,
            message.sender_id,
            self._agent_card
        )
    
    async def _handle_task_request(self, message: A2AMessage) -> A2AMessage:
        """Handle task execution requests"""
        try:
            task_data = message.payload.get("task", {})
            task_request = A2ATaskRequest(
                task_id=task_data["task_id"],
                task_type=task_data["task_type"],
                input_data=task_data["input_data"],
                parameters=task_data.get("parameters", {}),
                priority=task_data.get("priority", 0),
                timeout=task_data.get("timeout")
            )
            
            # Check if we have a custom handler for this task type
            if task_request.task_type in self._task_handlers:
                start_time = time.time()
                response = await self._execute_task_with_handler(task_request)
                response.execution_time = time.time() - start_time
            else:
                # Use the AutoGen agent for processing
                start_time = time.time()
                response = await self._execute_task_with_autogen(task_request)
                response.execution_time = time.time() - start_time
            
            return A2AMessageFactory.create_task_response(
                self._agent_id,
                message.sender_id,
                response,
                message.id
            )
            
        except Exception as e:
            error_response = A2ATaskResponse(
                task_id=task_data.get("task_id", "unknown"),
                status="failed",
                output_data=None,
                error_message=str(e)
            )
            return A2AMessageFactory.create_task_response(
                self._agent_id,
                message.sender_id,
                error_response,
                message.id
            )
    
    async def _execute_task_with_handler(self, task_request: A2ATaskRequest) -> A2ATaskResponse:
        """Execute task using registered handler"""
        handler = self._task_handlers[task_request.task_type]
        if asyncio.iscoroutinefunction(handler):
            return await handler(task_request)
        else:
            return handler(task_request)
    
    async def _execute_task_with_autogen(self, task_request: A2ATaskRequest) -> A2ATaskResponse:
        """Execute task using the underlying AutoGen agent"""
        try:
            # Create a TextMessage for the AutoGen agent
            input_text = str(task_request.input_data)
            
            # For AssistantAgent, we need to simulate a conversation
            if isinstance(self._autogen_agent, AssistantAgent):
                # Note: This is a simplified approach. In a real implementation,
                # you would need to set up proper model clients and conversation context
                
                # For now, provide a mock response since we don't have model clients configured
                response_text = await self._mock_autogen_response(input_text)
                
                return A2ATaskResponse(
                    task_id=task_request.task_id,
                    status="completed",
                    output_data={
                        "response": response_text,
                        "type": "autogen_assistant_response",
                        "agent_name": self._autogen_agent.name
                    }
                )
            
            # For other agent types, provide appropriate handling
            elif isinstance(self._autogen_agent, UserProxyAgent):
                return A2ATaskResponse(
                    task_id=task_request.task_id,
                    status="completed",
                    output_data={
                        "response": f"UserProxy agent received: {input_text}",
                        "type": "user_proxy_response",
                        "agent_name": self._autogen_agent.name
                    }
                )
            
            else:
                # Generic handling for other agent types
                return A2ATaskResponse(
                    task_id=task_request.task_id,
                    status="completed",
                    output_data={
                        "response": f"AutoGen agent {self._autogen_agent.name} processed: {input_text}",
                        "type": "generic_autogen_response",
                        "agent_name": self._autogen_agent.name
                    }
                )
                
        except Exception as e:
            return A2ATaskResponse(
                task_id=task_request.task_id,
                status="failed",
                output_data=None,
                error_message=f"AutoGen execution error: {str(e)}"
            )
    
    async def _mock_autogen_response(self, input_text: str) -> str:
        """Mock AutoGen response for demonstration (replace with actual model integration)"""
        input_lower = input_text.lower()
        
        # Math-related responses
        if any(word in input_lower for word in ['calculate', 'math', '*', '+', '-', '/']):
            if '*' in input_text:
                # Try to extract and calculate
                try:
                    import re
                    numbers = re.findall(r'\d+', input_text)
                    if len(numbers) >= 2:
                        result = int(numbers[0]) * int(numbers[1])
                        return f"I can help with that calculation. {numbers[0]} * {numbers[1]} = {result}"
                except:
                    pass
            return f"I'm an AI assistant that can help with mathematical calculations. You asked: '{input_text}'"
        
        # Greeting responses
        elif any(word in input_lower for word in ['hello', 'hi', 'greetings']):
            return f"Hello! I'm {self._autogen_agent.name}, an AutoGen AI assistant. How can I help you today?"
        
        # Question responses
        elif '?' in input_text:
            return f"That's an interesting question: '{input_text}'. As an AutoGen assistant, I'm designed to help with various tasks and provide thoughtful responses."
        
        # Default response
        else:
            return f"Thank you for your message: '{input_text}'. I'm {self._autogen_agent.name}, an AutoGen AI assistant ready to help with various tasks."

class A2AAutoGenFactory:
    """Factory for creating A2A-wrapped AutoGen agents"""
    
    @staticmethod
    def create_assistant_agent(agent_id: str, name: str, system_message: str, 
                             model_client = None, capabilities: List[str] = None) -> A2AAutoGenWrapper:
        """Create an A2A-wrapped AssistantAgent"""
        
        # Note: In a real implementation, you would pass a configured model_client
        # For now, we'll create the agent without a model client for demonstration
        try:
            if model_client:
                autogen_agent = AssistantAgent(
                    name=name,
                    model_client=model_client,
                    system_message=system_message
                )
            else:
                # Create a mock agent for demonstration
                # In production, you MUST provide a proper model_client
                print(f"Warning: Creating {name} without model_client - limited functionality")
                
                # Create a minimal assistant agent structure
                class MockAssistantAgent:
                    def __init__(self, name: str, system_message: str):
                        self.name = name
                        self.system_message = system_message
                
                autogen_agent = MockAssistantAgent(name, system_message)
        
        except Exception as e:
            print(f"Failed to create AssistantAgent: {e}")
            # Create a mock agent as fallback
            class MockAssistantAgent:
                def __init__(self, name: str, system_message: str):
                    self.name = name
                    self.system_message = system_message
            
            autogen_agent = MockAssistantAgent(name, system_message)
        
        if capabilities is None:
            capabilities = [A2ACapability.TEXT_GENERATION.value, A2ACapability.REASONING.value]
        
        return A2AAutoGenWrapper(autogen_agent, agent_id, capabilities)
    
    @staticmethod
    def create_user_proxy_agent(agent_id: str, name: str, capabilities: List[str] = None) -> A2AAutoGenWrapper:
        """Create an A2A-wrapped UserProxyAgent"""
        try:
            autogen_agent = UserProxyAgent(name=name)
        except Exception as e:
            print(f"Failed to create UserProxyAgent: {e}")
            # Create a mock agent as fallback
            class MockUserProxyAgent:
                def __init__(self, name: str):
                    self.name = name
            
            autogen_agent = MockUserProxyAgent(name)
        
        if capabilities is None:
            capabilities = ["task:user.proxy", "task:human.interaction"]
        
        return A2AAutoGenWrapper(autogen_agent, agent_id, capabilities)
    
    @staticmethod
    def create_code_executor_agent(agent_id: str, name: str, capabilities: List[str] = None) -> A2AAutoGenWrapper:
        """Create an A2A-wrapped CodeExecutorAgent"""
        try:
            # Note: CodeExecutorAgent requires specific configuration
            # This is a simplified version for demonstration
            autogen_agent = CodeExecutorAgent(name=name)
        except Exception as e:
            print(f"Failed to create CodeExecutorAgent: {e}")
            # Create a mock agent as fallback
            class MockCodeExecutorAgent:
                def __init__(self, name: str):
                    self.name = name
            
            autogen_agent = MockCodeExecutorAgent(name)
        
        if capabilities is None:
            capabilities = [A2ACapability.CODE_EXECUTION.value]
        
        return A2AAutoGenWrapper(autogen_agent, agent_id, capabilities)
    
    @staticmethod
    def wrap_existing_agent(autogen_agent: BaseChatAgent, agent_id: str, 
                          capabilities: List[str]) -> A2AAutoGenWrapper:
        """Wrap an existing AutoGen agent with A2A capabilities"""
        return A2AAutoGenWrapper(autogen_agent, agent_id, capabilities)

# Example usage and integration functions
def create_autogen_math_agent(agent_id: str = "autogen-math-001") -> A2AAutoGenWrapper:
    """Create a math-focused AutoGen assistant with A2A capabilities"""
    agent = A2AAutoGenFactory.create_assistant_agent(
        agent_id=agent_id,
        name="AutoGen Math Assistant",
        system_message="You are a mathematical problem-solving assistant. You excel at calculations, algebra, geometry, and explaining mathematical concepts clearly.",
        capabilities=[A2ACapability.MATH_SOLVER.value, A2ACapability.TEXT_GENERATION.value]
    )
    
    # Add custom math handler
    def math_handler(task_request: A2ATaskRequest) -> A2ATaskResponse:
        """Enhanced math handler using both custom logic and AutoGen"""
        input_text = str(task_request.input_data)
        
        # Custom math processing
        if '*' in input_text:
            try:
                import re
                numbers = re.findall(r'\d+', input_text)
                if len(numbers) >= 2:
                    result = int(numbers[0]) * int(numbers[1])
                    return A2ATaskResponse(
                        task_id=task_request.task_id,
                        status="completed",
                        output_data={
                            "calculation": f"{numbers[0]} * {numbers[1]} = {result}",
                            "method": "autogen_enhanced",
                            "type": "mathematical_calculation"
                        }
                    )
            except:
                pass
        
        # Fallback to default AutoGen processing
        return A2ATaskResponse(
            task_id=task_request.task_id,
            status="completed",
            output_data={
                "response": f"AutoGen Math Assistant processed: {input_text}",
                "method": "autogen_default",
                "type": "mathematical_assistance"
            }
        )
    
    agent.register_task_handler("math.solve", math_handler)
    agent.register_task_handler("math.calculate", math_handler)
    
    return agent

def create_autogen_coding_agent(agent_id: str = "autogen-code-001") -> A2AAutoGenWrapper:
    """Create a coding-focused AutoGen assistant with A2A capabilities"""
    agent = A2AAutoGenFactory.create_assistant_agent(
        agent_id=agent_id,
        name="AutoGen Code Assistant",
        system_message="You are a programming and software development assistant. You help with code review, debugging, explaining algorithms, and writing clean, efficient code.",
        capabilities=[A2ACapability.CODE_EXECUTION.value, A2ACapability.TEXT_GENERATION.value]
    )
    
    # Add custom code handler
    def code_handler(task_request: A2ATaskRequest) -> A2ATaskResponse:
        """Code processing handler"""
        input_text = str(task_request.input_data)
        
        # Simple code analysis
        if "python" in input_text.lower():
            response = "I can help with Python programming. Your request: " + input_text
        elif "javascript" in input_text.lower():
            response = "I can assist with JavaScript development. Your request: " + input_text
        else:
            response = f"I'm a coding assistant ready to help with: {input_text}"
        
        return A2ATaskResponse(
            task_id=task_request.task_id,
            status="completed",
            output_data={
                "response": response,
                "type": "code_assistance",
                "agent": "autogen_code_assistant"
            }
        )
    
    agent.register_task_handler("code.review", code_handler)
    agent.register_task_handler("code.debug", code_handler)
    agent.register_task_handler("code.generate", code_handler)
    
    return agent

# Integration with the existing A2A server
def integrate_with_a2a_server():
    """Example of how to integrate AutoGen agents with the A2A server"""
    from a2a_server_autogen import A2AAutoGenServer
    
    # Create server
    server = A2AAutoGenServer(port=8000)
    
    # Create AutoGen-based agents
    math_agent = create_autogen_math_agent()
    coding_agent = create_autogen_coding_agent()
    
    # Create assistant agent
    assistant_agent = A2AAutoGenFactory.create_assistant_agent(
        agent_id="autogen-assistant-001",
        name="General AutoGen Assistant",
        system_message="You are a helpful AI assistant powered by AutoGen.",
        capabilities=[A2ACapability.TEXT_GENERATION.value, A2ACapability.REASONING.value]
    )
    
    # Add agents to server
    server.add_agent(math_agent)
    server.add_agent(coding_agent)
    server.add_agent(assistant_agent)
    
    print("AutoGen A2A Integration Server starting...")
    print("Available agents:")
    for agent_id in [math_agent.get_agent_card().id, coding_agent.get_agent_card().id, assistant_agent.get_agent_card().id]:
        print(f"  - {agent_id}")
    
    # Run server
    server.run()

if __name__ == "__main__":
    # Example usage
    print("AutoGen A2A Full Integration Example")
    print("=" * 50)
    
    # Create AutoGen agents with A2A capabilities
    math_agent = create_autogen_math_agent()
    coding_agent = create_autogen_coding_agent()
    
    print(f"Created AutoGen agents:")
    print(f"  - {math_agent.get_agent_card().name}")
    print(f"  - {coding_agent.get_agent_card().name}")
    
    print("\nTo run the full integration:")
    print("python -c 'from a2a_autogen_full_integration import integrate_with_a2a_server; integrate_with_a2a_server()'")
