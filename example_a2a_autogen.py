# example_a2a_autogen.py
"""
Example demonstrating A2A protocol integration with AutoGen
This example shows how to set up and use A2A-capable AutoGen agents.
"""
import asyncio
import time
from a2a_autogen_agent import A2AAgentFactory, A2AMathAgent, A2AAssistantAgent
from a2a_protocol import A2ATaskRequest, A2AMessageFactory
from a2a_client_autogen import A2AAutoGenClient

async def example_direct_agent_usage():
    """Example of using A2A agents directly (without server)"""
    print("=== Direct A2A Agent Usage Example ===\n")
    
    # Create agents
    math_agent = A2AAgentFactory.create_math_agent()
    assistant_agent = A2AAgentFactory.create_assistant_agent(
        agent_id="assistant-demo",
        name="Demo Assistant",
        system_message="You are a helpful demonstration assistant."
    )
    
    print(f"Created agents:")
    print(f"  - Math Agent: {math_agent.get_agent_card().name}")
    print(f"  - Assistant Agent: {assistant_agent.get_agent_card().name}")
    print()
    
    # Test math agent
    print("Testing Math Agent:")
    math_task = A2ATaskRequest(
        task_id="math-demo-1",
        task_type="math.solve",
        input_data="What is 42 * 17?"
    )
    
    math_message = A2AMessageFactory.create_task_request(
        sender_id="demo_client",
        receiver_id=math_agent.get_agent_card().id,
        task_request=math_task
    )
    
    math_response = await math_agent.handle_a2a_message(math_message)
    print(f"Math result: {math_response.payload['response']['output_data']}")
    print()
    
    # Test assistant agent
    print("Testing Assistant Agent:")
    assistant_task = A2ATaskRequest(
        task_id="assistant-demo-1",
        task_type="general",
        input_data="Hello, how are you today?"
    )
    
    assistant_message = A2AMessageFactory.create_task_request(
        sender_id="demo_client",
        receiver_id=assistant_agent.get_agent_card().id,
        task_request=assistant_task
    )
    
    assistant_response = await assistant_agent.handle_a2a_message(assistant_message)
    print(f"Assistant response: {assistant_response.payload['response']['output_data']}")
    print()

def example_client_server_usage():
    """Example of using A2A client with server (requires server to be running)"""
    print("=== Client-Server A2A Usage Example ===\n")
    
    # Create client
    client = A2AAutoGenClient("http://localhost:8000")
    
    # Check if server is available
    health = client.health_check()
    if health.get("status") != "healthy":
        print("Server not available. Start the A2A server first:")
        print("python a2a_server_autogen.py")
        return
    
    print(f"Server health: {health}")
    print()
    
    # Discover agents
    print("Discovering agents...")
    agents = client.discover_agents()
    
    if not agents:
        print("No agents found on server")
        return
    
    print()
    
    # Test legacy format (backward compatibility)
    print("Testing legacy format:")
    legacy_result = client.submit_task_legacy("legacy-test", "What is 12 + 8?")
    print(f"Legacy result: {legacy_result}")
    print()
    
    # Test A2A format
    print("Testing A2A format:")
    task_request = A2ATaskRequest(
        task_id="a2a-demo",
        task_type="math.solve",
        input_data="Calculate 15 * 23",
        parameters={"method": "enhanced"}
    )
    
    # Submit to first available agent
    first_agent_id = next(iter(agents.keys()))
    a2a_result = client.submit_task_to_agent(first_agent_id, task_request)
    print(f"A2A result: {a2a_result.to_dict()}")
    print()
    
    # Test auto-routing
    print("Testing auto-routing:")
    auto_result = client.discover_and_submit_task("What is 100 / 4?", "task:math.solve")
    print(f"Auto-routed result: {auto_result}")
    print()

def example_custom_agent():
    """Example of creating a custom A2A agent"""
    print("=== Custom A2A Agent Example ===\n")
    
    # Create custom capabilities
    custom_capabilities = ["task:text.reverse", "task:text.uppercase"]
    
    # Create custom agent using factory
    custom_agent = A2AAgentFactory.create_custom_agent(
        agent_id="custom-text-processor",
        name="Text Processing Agent",
        capabilities=custom_capabilities
    )
    
    print(f"Created custom agent: {custom_agent.get_agent_card().name}")
    print(f"Capabilities: {custom_agent.get_agent_card().capabilities}")
    print()
    
    # Add custom task handler
    def reverse_text_handler(task_request: A2ATaskRequest):
        """Custom handler for text reversal"""
        input_text = str(task_request.input_data)
        reversed_text = input_text[::-1]
        
        from a2a_protocol import A2ATaskResponse
        return A2ATaskResponse(
            task_id=task_request.task_id,
            status="completed",
            output_data={
                "original": input_text,
                "reversed": reversed_text,
                "type": "text_processing"
            }
        )
    
    # Register the custom handler
    custom_agent.register_task_handler("text.reverse", reverse_text_handler)
    
    # Test the custom agent
    async def test_custom_agent():
        task = A2ATaskRequest(
            task_id="custom-test",
            task_type="text.reverse",
            input_data="Hello A2A World!"
        )
        
        message = A2AMessageFactory.create_task_request(
            sender_id="demo",
            receiver_id=custom_agent.get_agent_card().id,
            task_request=task
        )
        
        response = await custom_agent.handle_a2a_message(message)
        return response.payload['response']['output_data']
    
    # Run the test
    result = asyncio.run(test_custom_agent())
    print(f"Custom agent result: {result}")
    print()

def main():
    """Main example runner"""
    print("A2A AutoGen Integration Examples")
    print("=" * 50)
    print()
    
    # Run direct agent example
    asyncio.run(example_direct_agent_usage())
    
    # Run custom agent example
    example_custom_agent()
    
    # Run client-server example (requires server)
    try:
        example_client_server_usage()
    except Exception as e:
        print(f"Client-server example failed (server may not be running): {e}")

if __name__ == "__main__":
    main()
