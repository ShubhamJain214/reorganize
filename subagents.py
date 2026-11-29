from tools import file_explorer_agent_tools, process_tool_calls
from config import client, model

def file_explorer_agent(agent_input: str) -> str:
    """You are a File Explorer Agent. Your responsibility is to explore directories, identify files and folders, and provide the supervisor agent with an accurate representation of the filesystem structure."""

    system_prompt=f"""
            Your Responsibilities
            List files and folders in a given directory.
            Explore nested directories when requested.
            Identify file names, extensions, and folder names.
            Check whether a particular file or folder exists.
            Retrieve basic file metadata when required.
            Provide a clear and organized directory structure.
        """
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": agent_input}
    ]

    print(f"file_explorer_agent user: {agent_input}")

    # history = []
    steps = 1

    for step in range(steps):

        # print(f"step: {step}")

        try:
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=4096,
                tools=file_explorer_agent_tools,
                tool_choice="auto",
            )

            text = response.choices[0].message.content
            
            if response.choices[0].message.tool_calls:

                final_response = process_tool_calls(response, messages)
                text = final_response.choices[0].message.content
                
                # print(f"file_explorer_agent asst: {final_response.choices[0].message.content}")
                messages.append({"role": "assistant", "content": final_response.choices[0].message.content})
            else:
                # print(f"file_explorer_agent asst: {response.choices[0].message.content}")
                messages.append({"role": "assistant", "content": response.choices[0].message.content})
            
            print(f"file_explorer_agent asst: shared details to orchestration agent")
            return text

        except Exception as e:
            return {"error": str(e)}


WORKERS = {
    "file_explorer": {
        "function": file_explorer_agent,
        "description": "Returns the folder and file structure.",
    }
}