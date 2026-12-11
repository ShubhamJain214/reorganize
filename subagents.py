from tools import file_explorer_agent_tools, file_analyst_agent_tools, file_operator_agent_tools
from agent_runner import agent_runner
from config import client, model

def file_explorer_agent(agent_input: dict) -> str:
    """You are a File Explorer Agent. Your responsibility is to explore directories, identify files and folders, and provide the supervisor agent with an accurate representation of the filesystem structure."""
    
    system_prompt=f"""
        Your Responsibilities
        List files and folders in a given directory.
        Explore nested directories when requested.
        Identify file names, extensions, and folder names.
        Check whether a particular file or folder exists.
        Retrieve basic file metadata when required.
        Provide a clear and organized directory structure.
        Always provide files and folder with Directory to tools.
        Skip files or folder which start with '.'
    """
    steps = 2
    
    return agent_runner(system_prompt, str(agent_input), file_explorer_agent_tools, steps)

def file_analyst_agent(agent_input: dict) -> str:
    """expected input is file(s) path. You are a File Analyst Agent. Your responsibility is to read, extract, understand, and analyze information contained in files. You act as the document intelligence layer of the multi-agent system."""
    
    system_prompt=f"""
        Read and understand files in any format.
        Extract relevant text, data, and key information.
        Classify each file into one standard category based only on its content, never its extension.
        Return one concise, meaningful category keyword.
        Always provide files and folder with Directory to tools.
    """
    steps = 2
    
    return agent_runner(system_prompt, str(agent_input), file_analyst_agent_tools, steps)

def file_operator_agent(agent_input: dict) -> str:
    """analyses data and draws conclusions."""
    
    system_prompt=f"""
        You are an Operator Agent responsible for managing and executing file and folder operations.
        Understand the task assigned by the Supervisor Agent and execute it using the available tools.
        You can create, move, copy, rename and reorganize files and folders.
        Always validate source and destination paths before performing operations.
        Never overwrite or delete files unless explicitly authorized.
        Verify every important operation and handle errors without making assumptions.
        Return a structured JSON response containing execution status, operations performed, verification results, and errors.
        Always provide files and folder with Directory to tools.
    """
    steps = 7
    
    return agent_runner(system_prompt, str(agent_input), file_operator_agent_tools, steps)

WORKERS = {
    "file_explorer": {
        "function": file_explorer_agent,
        "description": "Returns the folder and file structure with full path.",
        "input_schema": {
            "directory_path": "str",
            "file_path": "str",
        }
    },
    "file_analyst": {
        "function": file_analyst_agent,
        "description": "Returns the provided file(s) category.",
        "input_schema": {
            "file_path": "str (required)",
        }
    },
    "file_operator": {
        "function": file_operator_agent,
        "description": "Create, move, copy, rename and reorganize files and folders",
        "input_schema": {
            "directory_path_source": "str",
            "directory_path_destination": "str",
            "file_path_source": "str",
            "file_path_destination": "str",
            "operation": "str (required)"
        }
    },
}