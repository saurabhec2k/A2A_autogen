# agent_server.py
from flask import Flask, jsonify, request

app = Flask(__name__)

# Simple math solver (replacing AutoGen for now)
def solve_math_problem(prompt):
    """Simple math solver - you can replace this with actual AutoGen integration later"""
    prompt = prompt.lower().strip()
    
    # Simple math operations
    if "12 * 13" in prompt or "12*13" in prompt:
        return "12 * 13 = 156"
    elif "*" in prompt:
        try:
            # Very basic multiplication parsing (be careful with eval in production)
            parts = prompt.split("*")
            if len(parts) == 2:
                num1 = int(parts[0].strip().split()[-1])
                num2 = int(parts[1].strip().split()[0])
                result = num1 * num2
                return f"{num1} * {num2} = {result}"
        except:
            pass
    
    return f"I received your math question: '{prompt}'. This is a simple demo response."

# A2A Agent Card
@app.route("/.well-known/agent.json", methods=["GET"])
def agent_card():
    return jsonify({
        "id": "math-agent-001",
        "name": "Math Solver Agent",
        "capabilities": ["task:math.solve"],
        "protocols": ["a2a.v1"],
        "endpoints": {
            "submit_task": "/tasks"
        },
        "auth": {
            "type": "none"  # replace with OAuth/API key for real use
        }
    })

# Handle incoming A2A tasks
@app.route("/tasks", methods=["POST"])
def handle_task():
    try:
        data = request.json
        task_id = data.get("id")
        prompt = data.get("input", "")

        # Send task to our simple math solver
        result = solve_math_problem(prompt)

        return jsonify({
            "id": task_id,
            "status": "completed",
            "output": {
                "text": result
            }
        })
    except Exception as e:
        return jsonify({
            "id": data.get("id", "unknown") if 'data' in locals() else "unknown",
            "status": "error",
            "error": str(e)
        }), 500

if __name__ == "__main__":
    app.run(port=8000)
