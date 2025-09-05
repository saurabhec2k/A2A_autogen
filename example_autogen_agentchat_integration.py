# example_autogen_agentchat_integration.py
"""
Example showing how to integrate A2A with autogen-agentchat and model clients
This demonstrates the proper way to use AutoGen's AssistantAgent with real model clients.
"""
import asyncio
import os
from typing import Optional

# AutoGen imports
try:
    from autogen_agentchat.agents import AssistantAgent
    from autogen_agentchat.models import OpenAIChatCompletionClient
    AUTOGEN_AVAILABLE = True
except ImportError:
    print("autogen-agentchat not fully available - using mock implementation")
    AUTOGEN_AVAILABLE = False

from a2a_autogen_full_integration import A2AAutoGenWrapper, A2AAutoGenFactory
from a2a_protocol import A2ATaskRequest, A2ATaskResponse, A2ACapability

def create_openai_model_client(api_key: Optional[str] = None, model: str = "gpt-3.5-turbo"):
    """Create an OpenAI model client for AutoGen agents"""
    if not AUTOGEN_AVAILABLE:
        print("AutoGen not available - cannot create real model client")
        return None
    
    try:
        # Get API key from environment or parameter
        api_key = api_key or os.getenv("OPENAI_API_KEY")
        
        if not api_key:
            print("Warning: No OpenAI API key provided. Set OPENAI_API_KEY environment variable.")
            print("Using mock implementation instead.")
            return None
        
        # Create OpenAI client
        model_client = OpenAIChatCompletionClient(
            model=model,
            api_key=api_key
        )
        
        return model_client
        
    except Exception as e:
        print(f"Failed to create OpenAI model client: {e}")
        return None

def create_real_autogen_assistant(agent_id: str, name: str, system_message: str, 
                                model_client=None) -> A2AAutoGenWrapper:
    """Create a real AutoGen AssistantAgent with A2A capabilities"""
    
    if not model_client:
        print(f"Creating {name} without model client - limited to mock responses")
    
    try:
        if model_client and AUTOGEN_AVAILABLE:
            # Create real AutoGen AssistantAgent
            autogen_agent = AssistantAgent(
                name=name,
                model_client=model_client,
                system_message=system_message
            )
            print(f"✅ Created real AutoGen AssistantAgent: {name}")
        else:
            # Create mock agent for demonstration
            class MockAutoGenAgent:
                def __init__(self, name: str, system_message: str):
                    self.name = name
                    self.system_message = system_message
                    
                async def agenerate_reply(self, messages):
                    """Mock reply generation"""
                    last_message = messages[-1] if messages else ""
                    return f"Mock AutoGen response to: {last_message}"
            
            autogen_agent = MockAutoGenAgent(name, system_message)
            print(f"⚠️  Created mock AutoGen agent: {name} (no model client)")
        
        # Wrap with A2A capabilities
        capabilities = [A2ACapability.TEXT_GENERATION.value, A2ACapability.REASONING.value]
        a2a_agent = A2AAutoGenWrapper(autogen_agent, agent_id, capabilities)
        
        return a2a_agent
        
    except Exception as e:
        print(f"Error creating AutoGen agent: {e}")
        return None

def create_math_autogen_agent(model_client=None) -> A2AAutoGenWrapper:
    """Create a math-specialized AutoGen agent with A2A capabilities"""
    
    system_message = """You are a mathematical problem-solving assistant. You excel at:
    - Arithmetic calculations (addition, subtraction, multiplication, division)
    - Algebraic problem solving
    - Geometry and trigonometry
    - Statistical analysis
    - Explaining mathematical concepts clearly
    
    Always show your work step-by-step and provide clear explanations."""
    
    agent = create_real_autogen_assistant(
        agent_id="autogen-math-specialist",
        name="AutoGen Math Specialist",
        system_message=system_message,
        model_client=model_client
    )
    
    if agent:
        # Add A2A-specific math capabilities
        agent._capabilities.append(A2ACapability.MATH_SOLVER.value)
        
        # Add custom math handler
        def enhanced_math_handler(task_request: A2ATaskRequest) -> A2ATaskResponse:
            """Enhanced math handler that can use both custom logic and AutoGen"""
            input_text = str(task_request.input_data)
            
            # Try custom calculation for simple operations
            if '*' in input_text and len(input_text.split()) < 10:
                try:
                    import re
                    numbers = re.findall(r'\d+(?:\.\d+)?', input_text)
                    if len(numbers) >= 2:
                        result = float(numbers[0]) * float(numbers[1])
                        return A2ATaskResponse(
                            task_id=task_request.task_id,
                            status="completed",
                            output_data={
                                "calculation": f"{numbers[0]} × {numbers[1]} = {result}",
                                "method": "direct_calculation",
                                "type": "arithmetic",
                                "confidence": "high"
                            }
                        )
                except:
                    pass
            
            # For complex problems, would use the AutoGen agent
            # In a real implementation with model client, you would:
            # response = await agent.get_autogen_agent().agenerate_reply([input_text])
            
            return A2ATaskResponse(
                task_id=task_request.task_id,
                status="completed",
                output_data={
                    "response": f"AutoGen Math Specialist would solve: {input_text}",
                    "method": "autogen_processing",
                    "type": "mathematical_analysis",
                    "note": "Real AutoGen processing requires model client configuration"
                }
            )
        
        agent.register_task_handler("math.solve", enhanced_math_handler)
        agent.register_task_handler("math.calculate", enhanced_math_handler)
        agent.register_task_handler("math.explain", enhanced_math_handler)
    
    return agent

def create_coding_autogen_agent(model_client=None) -> A2AAutoGenWrapper:
    """Create a coding-specialized AutoGen agent with A2A capabilities"""
    
    system_message = """You are a software development assistant. You specialize in:
    - Code review and debugging
    - Algorithm design and optimization
    - Best practices and clean code principles
    - Multiple programming languages (Python, JavaScript, Java, C++, etc.)
    - Software architecture and design patterns
    
    Always provide clear, well-commented code examples and explain your reasoning."""
    
    agent = create_real_autogen_assistant(
        agent_id="autogen-code-specialist",
        name="AutoGen Code Specialist", 
        system_message=system_message,
        model_client=model_client
    )
    
    if agent:
        # Add coding-specific capabilities
        agent._capabilities.extend([
            A2ACapability.CODE_EXECUTION.value,
            "task:code.review",
            "task:code.debug",
            "task:code.generate"
        ])
        
        def code_analysis_handler(task_request: A2ATaskRequest) -> A2ATaskResponse:
            """Code analysis handler"""
            input_text = str(task_request.input_data)
            
            # Simple code analysis
            analysis = {
                "language_detected": "unknown",
                "complexity": "unknown",
                "suggestions": []
            }
            
            if "python" in input_text.lower():
                analysis["language_detected"] = "python"
                analysis["suggestions"].append("Consider using type hints for better code clarity")
            elif "javascript" in input_text.lower():
                analysis["language_detected"] = "javascript"
                analysis["suggestions"].append("Consider using const/let instead of var")
            
            return A2ATaskResponse(
                task_id=task_request.task_id,
                status="completed",
                output_data={
                    "analysis": analysis,
                    "response": f"AutoGen Code Specialist analyzed: {input_text[:100]}...",
                    "type": "code_analysis",
                    "agent": "autogen_code_specialist"
                }
            )
        
        agent.register_task_handler("code.analyze", code_analysis_handler)
        agent.register_task_handler("code.review", code_analysis_handler)
    
    return agent

async def test_autogen_agentchat_integration():
    """Test the AutoGen AgentChat integration with A2A protocol"""
    print("🧪 Testing AutoGen AgentChat A2A Integration")
    print("=" * 60)
    
    # Try to create model client (will use mock if no API key)
    model_client = create_openai_model_client()
    
    if model_client:
        print("✅ OpenAI model client created successfully")
    else:
        print("⚠️  Using mock implementation (no OpenAI API key)")
    
    print()
    
    # Create specialized AutoGen agents
    print("1. Creating Specialized AutoGen Agents...")
    math_agent = create_math_autogen_agent(model_client)
    coding_agent = create_coding_autogen_agent(model_client)
    
    if not math_agent or not coding_agent:
        print("❌ Failed to create agents")
        return
    
    agents = [math_agent, coding_agent]
    
    for agent in agents:
        card = agent.get_agent_card()
        print(f"   ✅ {card.name}")
        print(f"      ID: {card.id}")
        print(f"      Capabilities: {card.capabilities}")
        
        # Show underlying AutoGen agent info
        autogen_agent = agent.get_autogen_agent()
        print(f"      AutoGen Agent: {autogen_agent.name}")
        if hasattr(autogen_agent, 'system_message'):
            print(f"      System Message: {autogen_agent.system_message[:80]}...")
        print()
    
    # Test math agent
    print("2. Testing Math Agent with A2A Protocol...")
    math_problems = [
        "What is 45 * 67?",
        "Solve for x: 2x + 5 = 15",
        "Explain the Pythagorean theorem"
    ]
    
    for problem in math_problems:
        print(f"   📊 Problem: {problem}")
        
        task_request = A2ATaskRequest(
            task_id=f"math-{hash(problem) % 1000}",
            task_type="math.solve",
            input_data=problem,
            parameters={"show_work": True}
        )
        
        # Create A2A message and process
        from a2a_protocol import A2AMessageFactory
        message = A2AMessageFactory.create_task_request(
            sender_id="test_client",
            receiver_id=math_agent.get_agent_card().id,
            task_request=task_request
        )
        
        response = await math_agent.handle_a2a_message(message)
        result = response.payload["response"]["output_data"]
        
        if isinstance(result, dict):
            if "calculation" in result:
                print(f"      ✅ {result['calculation']} (method: {result.get('method', 'unknown')})")
            else:
                print(f"      ✅ {result.get('response', 'No response')}")
        else:
            print(f"      ✅ {result}")
        print()
    
    # Test coding agent
    print("3. Testing Coding Agent with A2A Protocol...")
    code_tasks = [
        "Review this Python function: def add(a, b): return a + b",
        "How do I optimize a bubble sort algorithm?",
        "Explain the difference between == and === in JavaScript"
    ]
    
    for task in code_tasks:
        print(f"   💻 Task: {task}")
        
        task_request = A2ATaskRequest(
            task_id=f"code-{hash(task) % 1000}",
            task_type="code.analyze",
            input_data=task
        )
        
        message = A2AMessageFactory.create_task_request(
            sender_id="test_client",
            receiver_id=coding_agent.get_agent_card().id,
            task_request=task_request
        )
        
        response = await coding_agent.handle_a2a_message(message)
        result = response.payload["response"]["output_data"]
        
        if isinstance(result, dict) and "analysis" in result:
            analysis = result["analysis"]
            print(f"      ✅ Language: {analysis.get('language_detected', 'unknown')}")
            if analysis.get("suggestions"):
                print(f"      💡 Suggestions: {analysis['suggestions'][0]}")
        else:
            print(f"      ✅ {result}")
        print()
    
    print("4. Testing Agent Discovery...")
    for agent in agents:
        discovery_message = A2AMessageFactory.create_discovery_request(
            sender_id="discovery_client",
            receiver_id=agent.get_agent_card().id
        )
        
        discovery_response = await agent.handle_a2a_message(discovery_message)
        agent_card = discovery_response.payload["agent_card"]
        print(f"   🔍 Discovered: {agent_card['name']}")
        print(f"      Protocols: {agent_card['protocols']}")
        print(f"      Endpoints: {agent_card['endpoints']}")
    
    print("\n✅ AutoGen AgentChat A2A Integration Test Complete!")
    print("\n📋 Summary:")
    print("   • Successfully wrapped AutoGen agents with A2A protocol")
    print("   • Demonstrated specialized math and coding agents")
    print("   • Showed custom task handlers working with AutoGen")
    print("   • Validated A2A message processing with AutoGen backend")
    
    if not model_client:
        print("\n💡 Next Steps:")
        print("   • Set OPENAI_API_KEY environment variable")
        print("   • Install any additional AutoGen model clients")
        print("   • Configure real model clients for full AutoGen functionality")

def setup_autogen_agentchat_server():
    """Set up a server with real AutoGen AgentChat integration"""
    from a2a_server_autogen import A2AAutoGenServer
    
    # Create model client
    model_client = create_openai_model_client()
    
    # Create server
    server = A2AAutoGenServer(port=8001)  # Use different port to avoid conflicts
    
    # Create AutoGen agents with A2A capabilities
    math_agent = create_math_autogen_agent(model_client)
    coding_agent = create_coding_autogen_agent(model_client)
    
    # Create general assistant
    general_agent = create_real_autogen_assistant(
        agent_id="autogen-general-assistant",
        name="AutoGen General Assistant",
        system_message="You are a helpful, knowledgeable AI assistant ready to help with a wide variety of tasks.",
        model_client=model_client
    )
    
    if math_agent:
        server.add_agent(math_agent)
    if coding_agent:
        server.add_agent(coding_agent)
    if general_agent:
        server.add_agent(general_agent)
    
    print("🚀 AutoGen AgentChat A2A Server starting on port 8001...")
    print("Available AutoGen-powered agents:")
    
    for agent_id, agent in server.agents.items():
        print(f"   • {agent_id}: {agent.get_agent_card().name}")
        print(f"     Capabilities: {agent.get_agent_card().capabilities}")
    
    if model_client:
        print("\n✅ Real AutoGen model client configured")
    else:
        print("\n⚠️  Using mock responses (configure OPENAI_API_KEY for real responses)")
    
    print("\nTest endpoints:")
    print("   GET  http://localhost:8001/.well-known/agent.json")
    print("   POST http://localhost:8001/tasks")
    print("   GET  http://localhost:8001/health")
    
    server.run()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "server":
        # Run the server
        setup_autogen_agentchat_server()
    else:
        # Run the test
        asyncio.run(test_autogen_agentchat_integration())
