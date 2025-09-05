# agent_client.py
import requests

# A simple HTTP client for agent communication
# Note: AutoGen agent setup commented out - requires model client configuration

def discover_agent_card(base_url):
    resp = requests.get(f"{base_url}/.well-known/agent.json")
    return resp.json()

def submit_task(base_url, task_id, input_text):
    resp = requests.post(f"{base_url}/tasks", json={
        "id": task_id,
        "input": input_text
    })
    
    print(f"Status Code: {resp.status_code}")
    print(f"Response Text: '{resp.text}'")
    
    if resp.status_code != 200:
        print(f"Server returned error status: {resp.status_code}")
        return {"error": f"Server error: {resp.status_code}"}
    
    if not resp.text.strip():
        print("Server returned empty response")
        return {"error": "Empty response from server"}
    
    try:
        return resp.json()
    except requests.exceptions.JSONDecodeError as e:
        print(f"Failed to parse JSON: {e}")
        return {"error": "Invalid JSON response", "raw_response": resp.text}

if __name__ == "__main__":
    # Discover MathAgent
    base_url = "http://localhost:8000"
    card = discover_agent_card(base_url)
    print("Discovered Agent:", card["name"])

    # Submit a task
    task_id = "task-123"
    response = submit_task(base_url, task_id, "What is 12 * 13?")
    print("Task Response:", response)
