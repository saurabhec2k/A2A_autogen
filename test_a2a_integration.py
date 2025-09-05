# test_a2a_integration.py
"""
Simple test to demonstrate A2A AutoGen integration without server dependencies
"""
import asyncio
from a2a_autogen_agent import A2AAgentFactory, A2AMathAgent, A2AAssistantAgent
from a2a_protocol import A2ATaskRequest, A2AMessageFactory
from a2a_client_autogen import quick_discover, quick_task, quick_math_task

async def test_direct_agents():
    """Test A2A agents directly"""
    print("🚀 Testing A2A AutoGen Integration")
    print("=" * 50)
    
    # Create different types of agents
    print("\n1. Creating A2A Agents...")
    math_agent = A2AAgentFactory.create_math_agent(
        agent_id="math-solver-123",
        name="Advanced Math Agent"
    )
    
    assistant_agent = A2AAgentFactory.create_assistant_agent(
        agent_id="assistant-456",
        name="Helpful Assistant",
        system_message="I'm a friendly AI assistant specialized in helping with various tasks."
    )
    
    custom_agent = A2AAgentFactory.create_custom_agent(
        agent_id="custom-789",
        name="Text Processor",
        capabilities=["task:text.process", "task:data.analyze"]
    )
    
    agents = [math_agent, assistant_agent, custom_agent]
    
    for agent in agents:
        card = agent.get_agent_card()
        print(f"   ✓ {card.name} (ID: {card.id})")
        print(f"     Capabilities: {card.capabilities}")
    
    print("\n2. Testing Agent Discovery...")
    for agent in agents:
        # Test discovery
        discovery_message = A2AMessageFactory.create_discovery_request(
            sender_id="test_client",
            receiver_id=agent.get_agent_card().id
        )
        
        discovery_response = await agent.handle_a2a_message(discovery_message)
        agent_card = discovery_response.payload["agent_card"]
        print(f"   ✓ Discovered: {agent_card['name']}")
    
    print("\n3. Testing Math Agent...")
    math_problems = [
        "What is 25 * 16?",
        "Calculate 144 / 12",
        "What is 15 + 27?"
    ]
    
    for problem in math_problems:
        task_request = A2ATaskRequest(
            task_id=f"math-{hash(problem) % 1000}",
            task_type="math.solve",
            input_data=problem
        )
        
        message = A2AMessageFactory.create_task_request(
            sender_id="test_client",
            receiver_id=math_agent.get_agent_card().id,
            task_request=task_request
        )
        
        response = await math_agent.handle_a2a_message(message)
        result = response.payload["response"]["output_data"]
        print(f"   📊 {problem} → {result}")
    
    print("\n4. Testing Assistant Agent...")
    assistant_tasks = [
        "Hello, how are you?",
        "What can you help me with?",
        "Tell me about artificial intelligence"
    ]
    
    for task_text in assistant_tasks:
        task_request = A2ATaskRequest(
            task_id=f"assist-{hash(task_text) % 1000}",
            task_type="general",
            input_data=task_text
        )
        
        message = A2AMessageFactory.create_task_request(
            sender_id="test_client",
            receiver_id=assistant_agent.get_agent_card().id,
            task_request=task_request
        )
        
        response = await assistant_agent.handle_a2a_message(message)
        result = response.payload["response"]["output_data"]
        print(f"   💬 Question: {task_text}")
        print(f"      Response: {result['response']}")
    
    print("\n5. Testing Custom Agent with Handlers...")
    
    # Add custom handler to the custom agent
    def word_count_handler(task_request):
        from a2a_protocol import A2ATaskResponse
        text = str(task_request.input_data)
        word_count = len(text.split())
        char_count = len(text)
        
        return A2ATaskResponse(
            task_id=task_request.task_id,
            status="completed",
            output_data={
                "text": text,
                "word_count": word_count,
                "character_count": char_count,
                "analysis": f"Text contains {word_count} words and {char_count} characters"
            }
        )
    
    custom_agent.register_task_handler("text.analyze", word_count_handler)
    
    # Test the custom handler
    analysis_task = A2ATaskRequest(
        task_id="analysis-001",
        task_type="text.analyze",
        input_data="This is a sample text for analysis using A2A protocol integration with AutoGen agents."
    )
    
    message = A2AMessageFactory.create_task_request(
        sender_id="test_client",
        receiver_id=custom_agent.get_agent_card().id,
        task_request=analysis_task
    )
    
    response = await custom_agent.handle_a2a_message(message)
    result = response.payload["response"]["output_data"]
    print(f"   📝 Text Analysis Result:")
    print(f"      {result['analysis']}")
    
    print("\n6. Testing Error Handling...")
    
    # Test with unsupported task type
    error_task = A2ATaskRequest(
        task_id="error-test",
        task_type="unsupported.operation",
        input_data="This should trigger default handling"
    )
    
    message = A2AMessageFactory.create_task_request(
        sender_id="test_client",
        receiver_id=math_agent.get_agent_card().id,
        task_request=error_task
    )
    
    response = await math_agent.handle_a2a_message(message)
    result = response.payload["response"]
    print(f"   ⚠️  Unsupported task handling: {result['status']}")
    print(f"      Output: {result['output_data']}")
    
    print("\n✅ A2A AutoGen Integration Test Complete!")
    print("\nKey Features Demonstrated:")
    print("  • Agent discovery and capability advertisement")
    print("  • Standardized A2A message format")
    print("  • Multiple agent types (Math, Assistant, Custom)")
    print("  • Custom task handlers")
    print("  • Error handling and fallback responses")
    print("  • Asynchronous agent communication")

def test_protocol_features():
    """Test A2A protocol features"""
    print("\n🔧 Testing A2A Protocol Features")
    print("=" * 50)
    
    from a2a_protocol import (
        A2AAgentCard, A2AMessage, A2ATaskRequest, A2ATaskResponse,
        A2AMessageFactory, A2AProtocolValidator, A2ACapability
    )
    
    # Test agent card creation
    print("\n1. Agent Card Creation...")
    card = A2AAgentCard(
        id="test-agent",
        name="Test Agent",
        capabilities=[A2ACapability.MATH_SOLVER.value, A2ACapability.TEXT_GENERATION.value],
        protocols=["a2a.v1"],
        endpoints={"submit_task": "/tasks"},
        auth={"type": "none"},
        description="A test agent for demonstration"
    )
    
    print(f"   ✓ Created agent card: {card.name}")
    print(f"   ✓ Capabilities: {card.capabilities}")
    
    # Test validation
    print("\n2. Protocol Validation...")
    card_dict = card.to_dict()
    is_valid = A2AProtocolValidator.validate_agent_card(card_dict)
    print(f"   ✓ Agent card validation: {'✅ Valid' if is_valid else '❌ Invalid'}")
    
    # Test message creation
    print("\n3. Message Creation...")
    task_request = A2ATaskRequest(
        task_id="proto-test-123",
        task_type="math.solve",
        input_data="Test mathematical problem",
        parameters={"precision": "high", "method": "advanced"},
        priority=5,
        timeout=30
    )
    
    message = A2AMessageFactory.create_task_request(
        sender_id="client-001",
        receiver_id="test-agent",
        task_request=task_request
    )
    
    print(f"   ✓ Created message: {message.type.value}")
    print(f"   ✓ Message ID: {message.id}")
    print(f"   ✓ Task parameters: {task_request.parameters}")
    
    # Test message validation
    message_dict = message.to_dict()
    message_valid = A2AProtocolValidator.validate_message(message_dict)
    print(f"   ✓ Message validation: {'✅ Valid' if message_valid else '❌ Invalid'}")
    
    print("\n✅ Protocol Features Test Complete!")

if __name__ == "__main__":
    print("A2A AutoGen Integration - Comprehensive Test")
    print("=" * 60)
    
    # Run async tests
    asyncio.run(test_direct_agents())
    
    # Run sync tests
    test_protocol_features()
    
    print(f"\n🎉 All tests completed successfully!")
    print("\nNext Steps:")
    print("  1. Start the A2A server: python a2a_server_autogen.py")
    print("  2. Test client-server communication: python a2a_client_autogen.py")
    print("  3. Explore the full example: python example_a2a_autogen.py")
    print("  4. Read the documentation: README_A2A_AutoGen.md")
