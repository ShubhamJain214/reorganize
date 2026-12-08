import json
from subagents import WORKERS
from config import client, model

orch_agent_system_prompt = f"""
                        You are a task orchestrator.
                        Available agents: {list(WORKERS.keys())}.
            
                        Each turn, choose the NEXT single action to take, either choose the agent or DONE if the task is complete.
    
                        'action' can be a agent or DONE. agent should be one of the agent from the Available agents.
                        'input' could be string information as per agent expectation. Any additional information should be in input.
                        'final_answer' provide only if the action is DONE.
                        """


orch_agent_response_schema = {
    "type": "object",
    "description": "Select the appropriate worker agent and provide its specific task.",
    "properties": {
        "action": {
            "type": "string",
            "enum": [*WORKERS.keys(), "DONE"],
            "description": "Name of the worker agent to execute."
        },
        "input": {
            "type": "string",
            "description": "Specific instructions and task for the selected worker."
        },
        "final_answer": {
            "type": "string",
            "description": "Summerization of messages."
        }
    },
        "required": ["action", "input", "final_answer"],
    "additionalProperties": False
}

def orchestration_agent(user_input: str, system_prompt: str = orch_agent_system_prompt) -> dict:

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_input}
    ]

    print(f'USER      |               |{user_input}')

    history = []
    steps = 3

    for step in range(steps):

        # print(f"step: {step}")

        try:
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=4096,
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": "orchestration_agent_response",
                        "strict": True,
                        "schema": orch_agent_response_schema
                    }
                },
            )

        except Exception as e:
            return {"error": str(e)}

        text = response.choices[0].message.content

        try:
            parsed_response = json.loads(text)
        except json.JSONDecodeError:
            return {
                "error": "Invalid JSON response",
                "raw_response": text
            }

        history.append(parsed_response)

        messages.append({"role": "assistant", "name": "orchestration_agent", "content": text})
        print(f'ASSISTANT | orchestration |{str(text)}')

        if parsed_response["action"] == "DONE":
            # messages.append({"role": "user", "content": "Done"})
            return {
                "status": "DONE",
                # "steps": step,
                # "history": history,
                "final_response": parsed_response["final_answer"]
            }

        agent_name = parsed_response["action"]
        result = WORKERS[agent_name]["function"](parsed_response["input"])

        messages.append({"role": "user", "name": agent_name+"_agent", "content": result})
        print(f'USER      | {agent_name} |{str(result)}')

    return {
        "status": "max_steps_reached",
        # "steps": step+1,
        # "history": history,
        "final_response": parsed_response
    }