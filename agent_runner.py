from tools import process_tool_calls
from config import client, model
from config import YELLOW, GREEN, RESET

def agent_runner(agent_system_prompt: str, agent_input: str, agent_tools: list, agent_steps: int) -> str:

    messages = [
        {"role": "system", "content": agent_system_prompt},
        {"role": "user", "content": agent_input}
    ]

    print(f'\n{YELLOW}================== Way to Internal Response ============================================================================{RESET}')
    print(f'{YELLOW}=========|USER      ||               |{agent_input}{RESET}')

    for step in range(agent_steps):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=4096,
                tools=agent_tools,
                tool_choice="auto",
            )

            if response.choices[0].message.tool_calls:
                if response.choices[0].message.content:
                    print(f'{GREEN}=========|ASSISTANT ||               |{response.choices[0].message.content}{RESET}')
                messages = process_tool_calls(response, messages)

            else:
                messages.append({"role": "assistant", "content": response.choices[0].message.content})
                print(f'{YELLOW}================== Way to Final Response ==============================================================================={RESET}')
                return response.choices[0].message.content

        except Exception as e: 
            return str({"error": str(e)})

    # Steps exhausted: ask the agent to summarize its progress
    messages.append({
        "role": "user",
        "content": """
            Your execution step limit has been reached.
        
            Do not call any more tools.
            Based on the conversation and tool results so far,
            provide a brief point-to-point summary containing:
        
            1. Objective of the task.
            2. Work successfully completed.
            3. Work still pending.
            4. Any errors or blockers.
            5. Recommended next steps.
        
            Clearly state that the task is incomplete if any work remains.
        """
    })
    
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        max_tokens=2048,
        tool_choice="none"
    )
    
    return response.choices[0].message.content