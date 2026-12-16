import json
from subagents import WORKERS
from config import client, model
from config import GREEN, BLUE, RESET

orch_agent_system_prompt = f"""
                        You are a task orchestrator.
                        Available agents: {list(WORKERS)}.
            
                        Each turn, choose the NEXT single action to take, either choose the agent or DONE if the task is complete.
    
                        'action' can be a agent or DONE. agent should be one of the agent from the Available agents.
                        'input' could be string information as per agent expectation. Any additional information should be in input. Always provide Directory.
                        'final_answer' provide only if the action is DONE.

                        Do not repeat completed operations.
                        Resume from the pending tasks.
                        Resolve blockers wherever possible.
                        Verify the remaining work.
                        Return completed only when the entire objective is achieved.
                        """


orch_agent_response_schema = {
    "type": "object",
    "oneOf": [
        {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": [name]
                },
                "input": worker["input_schema"],
                "final_answer": {
                    "type": "string"
                }
            },
            "required": ["action", "input", "final_answer"],
            "additionalProperties": False
        }
        for name, worker in WORKERS.items()
    ] + [
        {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["DONE"]
                },
                "input": {
                    "type": "object",
                    "properties": {},
                    "required": [],
                    "additionalProperties": False
                },
                "final_answer": {
                    "type": "string"
                }
            },
            "required": ["action", "input", "final_answer"],
            "additionalProperties": False
        }
    ]
}

def orchestration_agent(user_input: str, system_prompt: str = orch_agent_system_prompt) -> dict:

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_input}
    ]

    print(f'\n{GREEN}USER      ||               \n{user_input}{RESET}')

    steps = 10
    for step in range(steps):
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

        messages.append({"role": "assistant", "name": "orchestration_agent", "content": text})
        print(f'\n{BLUE}ASSISTANT || orchestration \n{str(text)}{RESET}')

        if parsed_response["action"] == "DONE":
            return {
                "status": "DONE",
                "final_response": parsed_response["final_answer"]
            }

        agent_name = parsed_response["action"]
        result = WORKERS[agent_name]["function"](parsed_response["input"])

        messages.append({"role": "user", "name": agent_name+"_agent", "content": result})
        print(f'\n{GREEN}USER      || {agent_name} \n{str(result)}{RESET}')
        
    return {
        "status": "max_steps_reached",
        "final_response": parsed_response
    }