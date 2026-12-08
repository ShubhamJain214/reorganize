import os
import json
import shutil
from datetime import datetime
from pathlib import Path
import pandas as pd
from pypdf import PdfReader
from docx import Document
from config import client, model

# =========================================
# LIST FILES
# =========================================
def list_files(path: str) -> str:
    """List files and folders in a directory."""
    try:
        if not os.path.isdir(path):
            return f"Folder not found: {path}"

        items = []

        for item in os.scandir(path):
            item_type = "Folder" if item.is_dir() else "File"
            items.append(f"{os.path.join(path, item.name)}")

        return "\n".join(items) if items else "Folder is empty."

    except Exception as e:
        return f"Error: {e}"


# =====================================================
# 9. CHECK FILE EXISTS
# =====================================================
def file_exists(path: str) -> bool:
    """Check whether a file exists."""
    return os.path.isfile(path)


# =====================================================
# 10. GET FILE INFORMATION
# =====================================================
def get_file_info(path: str) -> str:
    """Get file metadata."""
    try:
        if not os.path.isfile(path):
            return f"File not found: {path}"

        stat = os.stat(path)

        return (
            f"File name: {os.path.basename(path)}\n"
            f"Full path: {os.path.abspath(path)}\n"
            f"Extension: {Path(path).suffix}\n"
            f"Size: {stat.st_size} bytes\n"
            f"Created: {datetime.fromtimestamp(stat.st_ctime)}\n"
            f"Modified: {datetime.fromtimestamp(stat.st_mtime)}"
        )

    except Exception as e:
        return f"Error: {e}"


# =====================================================
# 1. READ FILES
# =====================================================

def read_file_text(path: str) -> str:
    """Read a text or Markdown file."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Error: {e}"


def read_excel(path: str) -> str:
    """Read all sheets from an Excel file."""
    try:
        excel = pd.ExcelFile(path)
        result = []

        for sheet in excel.sheet_names:
            df = pd.read_excel(path, sheet_name=sheet)
            result.append(
                f"\n--- Sheet: {sheet} ---\n{df.to_string(index=False)}"
            )

        return "\n".join(result)

    except Exception as e:
        return f"Error: {e}"


def read_pdf(path: str) -> str:
    """Read text from a PDF file."""
    try:
        reader = PdfReader(path)
        result = []

        for page_num, page in enumerate(reader.pages, start=1):
            result.append(
                f"\n--- Page {page_num} ---\n"
                + (page.extract_text() or "")
            )

        return "\n".join(result)

    except Exception as e:
        return f"Error: {e}"


def read_word(path: str) -> str:
    """Read a Word document."""
    try:
        doc = Document(path)
        result = []

        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                result.append(paragraph.text)

        for table in doc.tables:
            for row in table.rows:
                result.append(
                    " | ".join(cell.text for cell in row.cells)
                )

        return "\n".join(result)

    except Exception as e:
        return f"Error: {e}"


def read_csv(path: str) -> str:
    """Read a CSV file."""
    try:
        return pd.read_csv(path).to_string(index=False)
    except Exception as e:
        return f"Error: {e}"


def read_document(path: str) -> str:
    """Read a document based on its extension."""

    extension = Path(path).suffix.lower()

    readers = {
        ".txt": read_file_text,
        ".md": read_file_text,
        ".xlsx": read_excel,
        ".xls": read_excel,
        ".pdf": read_pdf,
        ".docx": read_word,
        ".csv": read_csv,
    }

    reader = readers.get(extension)

    if not reader:
        return f"Unsupported file format: {extension}"

    return reader(path)

# =====================================================
# 2. COPY FILE
# =====================================================

def copy_file(source: str, destination: str) -> str:
    """Copy a file to another location."""
    try:
        if not os.path.isfile(source):
            return f"Source file not found: {source}"

        if os.path.isdir(destination):
            destination = os.path.join(
                destination, os.path.basename(source)
            )

        if os.path.exists(destination):
            return f"Destination already exists: {destination}"

        os.makedirs(os.path.dirname(os.path.abspath(destination)),
                    exist_ok=True)

        shutil.copy2(source, destination)

        return f"File copied successfully: {destination}"

    except Exception as e:
        return f"Error: {e}"


# =====================================================
# 3. CUT / MOVE FILE
# =====================================================

def cut_file(source: str, destination: str) -> str:
    """Move a file to another location."""
    try:
        if not os.path.isfile(source):
            return f"Source file not found: {source}"

        if os.path.isdir(destination):
            destination = os.path.join(
                destination, os.path.basename(source)
            )

        if os.path.exists(destination):
            return f"Destination already exists: {destination}"

        os.makedirs(os.path.dirname(os.path.abspath(destination)),
                    exist_ok=True)

        shutil.move(source, destination)

        return f"File moved successfully: {destination}"

    except Exception as e:
        return f"Error: {e}"


# =====================================================
# 4. PASTE FILE
# =====================================================

def paste_file(source: str, destination_folder: str) -> str:
    """Paste a file into a destination folder."""
    try:
        if not os.path.isfile(source):
            return f"Source file not found: {source}"

        os.makedirs(destination_folder, exist_ok=True)

        destination = os.path.join(
            destination_folder, os.path.basename(source)
        )

        if os.path.exists(destination):
            return f"Destination already exists: {destination}"

        shutil.copy2(source, destination)

        return f"File pasted successfully: {destination}"

    except Exception as e:
        return f"Error: {e}"


# =====================================================
# 5. DELETE FILE
# =====================================================

def delete_file(path: str, confirm: bool = False) -> str:
    """Delete a file. Requires explicit confirmation."""
    try:
        if not confirm:
            return "Deletion not performed. Confirmation required."

        if not os.path.isfile(path):
            return f"File not found: {path}"

        os.remove(path)

        return f"File deleted successfully: {path}"

    except Exception as e:
        return f"Error: {e}"


# =====================================================
# 6. RENAME FILE
# =====================================================

def rename_file(path: str, new_name: str) -> str:
    """Rename a file without overwriting an existing file."""
    try:
        if not os.path.isfile(path):
            return f"File not found: {path}"

        if os.path.basename(new_name) != new_name:
            return "Error: Provide only a file name, not a path."

        destination = os.path.join(
            os.path.dirname(path), new_name
        )

        if os.path.exists(destination):
            return f"Destination already exists: {destination}"

        os.rename(path, destination)

        return f"File renamed successfully: {destination}"

    except Exception as e:
        return f"Error: {e}"


# =====================================================
# 7. CREATE FOLDER
# =====================================================

def create_folder(path: str) -> str:
    """Create a new folder."""
    try:
        if os.path.exists(path):
            return f"Path already exists: {path}"

        # full_path = os.path.join(path, category)
        # os.makedirs(full_path)
        os.makedirs(path)

        return f"Folder created successfully: {path}"

    except Exception as e:
        return f"Error: {e}"

# =====================================================
# 11. COPY ENTIRE FOLDER
# =====================================================

def copy_folder(source: str, destination: str) -> str:
    """Copy an entire folder and its contents."""
    try:
        if not os.path.isdir(source):
            return f"Source folder not found: {source}"

        if os.path.exists(destination):
            return f"Destination already exists: {destination}"

        shutil.copytree(source, destination)

        return f"Folder copied successfully: {destination}"

    except Exception as e:
        return f"Error: {e}"


# =====================================================
# 12. MOVE ENTIRE FOLDER
# =====================================================

def move_folder(source: str, destination: str) -> str:
    """Move an entire folder and its contents."""
    try:
        if not os.path.isdir(source):
            return f"Source folder not found: {source}"

        if os.path.exists(destination):
            return f"Destination already exists: {destination}"

        os.makedirs(os.path.dirname(os.path.abspath(destination)),
                    exist_ok=True)

        shutil.move(source, destination)

        return f"Folder moved successfully: {destination}"

    except Exception as e:
        return f"Error: {e}"

file_explorer_agent_tools = [
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List full paths of files and folders in a directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Directory path"
                    }
                },
                "required": ["path"],
                "additionalProperties": False
            },
            "strict": True
        }
    },
    {
        "type": "function",
        "function": {
            "name": "file_exists",
            "description": "Check whether a file exists at the specified path. Returns true or false.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Path of the file to check."
                    }
                },
                "required": ["path"],
                "additionalProperties": False
            },
            "strict": True
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_file_info",
            "description": "Get file metadata including name, full path, extension, size, creation time and modification time.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Path of the file."
                    }
                },
                "required": ["path"],
                "additionalProperties": False
            },
            "strict": True
        }
    }
]

file_analyst_agent_tools = [
    {
        "type": "function",
        "function": {
            "name": "read_document",
            "description": "Read a document based on its file extension. Supports TXT, MD, PDF, XLSX, XLS, DOCX and CSV.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Absolute or relative path to the document."
                    }
                },
                "required": ["path"],
                "additionalProperties": False
            },
            "strict": True
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_excel",
            "description": "Read all sheets from an Excel file and return their contents as text.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Path to the Excel file."
                    }
                },
                "required": ["path"],
                "additionalProperties": False
            },
            "strict": True
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_pdf",
            "description": "Extract text from all pages of a PDF file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Path to the PDF file."
                    }
                },
                "required": ["path"],
                "additionalProperties": False
            },
            "strict": True
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_word",
            "description": "Read paragraphs and tables from a Word DOCX document.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Path to the Word document."
                    }
                },
                "required": ["path"],
                "additionalProperties": False
            },
            "strict": True
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_csv",
            "description": "Read a CSV file and return its contents as text.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Path to the CSV file."
                    }
                },
                "required": ["path"],
                "additionalProperties": False
            },
            "strict": True
        }
    },  
]

file_operator_agent_tools = [
    {
        "type": "function",
        "function": {
            "name": "copy_file",
            "description": "Copy a file from the source path to the destination path. Does not overwrite existing files.",
            "parameters": {
                "type": "object",
                "properties": {
                    "source": {
                        "type": "string",
                        "description": "Path of the source file."
                    },
                    "destination": {
                        "type": "string",
                        "description": "Destination file path or existing directory."
                    }
                },
                "required": ["source", "destination"],
                "additionalProperties": False
            },
            "strict": True
        }
    },
    {
        "type": "function",
        "function": {
            "name": "cut_file",
            "description": "Move a file from its source location to the destination location. This is equivalent to a cut operation. Does not overwrite existing files.",
            "parameters": {
                "type": "object",
                "properties": {
                    "source": {
                        "type": "string",
                        "description": "Path of the source file."
                    },
                    "destination": {
                        "type": "string",
                        "description": "Destination file path or existing directory."
                    }
                },
                "required": ["source", "destination"],
                "additionalProperties": False
            },
            "strict": True
        }
    },
    {
        "type": "function",
        "function": {
            "name": "paste_file",
            "description": "Copy a source file into the destination folder. Does not overwrite existing files.",
            "parameters": {
                "type": "object",
                "properties": {
                    "source": {
                        "type": "string",
                        "description": "Path of the file to paste."
                    },
                    "destination_folder": {
                        "type": "string",
                        "description": "Folder where the file should be pasted."
                    }
                },
                "required": ["source", "destination_folder"],
                "additionalProperties": False
            },
            "strict": True
        }
    },
    # {
    #     "type": "function",
    #     "function": {
    #         "name": "delete_file",
    #         "description": "Delete a file. Requires explicit user confirmation.",
    #         "parameters": {
    #             "type": "object",
    #             "properties": {
    #                 "path": {
    #                     "type": "string",
    #                     "description": "Path of the file to delete."
    #                 },
    #                 "confirm": {
    #                     "type": "boolean",
    #                     "description": "Must be true only after explicit user approval."
    #                 }
    #             },
    #             "required": ["path", "confirm"],
    #             "additionalProperties": False
    #         },
    #         "strict": True
    #     }
    # },
    {
        "type": "function",
        "function": {
            "name": "rename_file",
            "description": "Rename an existing file without overwriting another file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Current path of the file."
                    },
                    "new_name": {
                        "type": "string",
                        "description": "New file name, including extension if required."
                    }
                },
                "required": ["path", "new_name"],
                "additionalProperties": False
            },
            "strict": True
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_folder",
            "description": "Create a new directory at the specified path.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Full path of the folder to create."
                    },
                },
                "required": ["path"],
                "additionalProperties": False
            },
            "strict": True
        }
    },
    {
        "type": "function",
        "function": {
            "name": "copy_folder",
            "description": "Copy an entire folder, including its files and subdirectories, to another location. Does not overwrite existing destinations.",
            "parameters": {
                "type": "object",
                "properties": {
                    "source": {
                        "type": "string",
                        "description": "Source folder path."
                    },
                    "destination": {
                        "type": "string",
                        "description": "Destination folder path."
                    }
                },
                "required": ["source", "destination"],
                "additionalProperties": False
            },
            "strict": True
        }
    },
    {
        "type": "function",
        "function": {
            "name": "move_folder",
            "description": "Move an entire folder, including its contents, to another location. Does not overwrite existing destinations.",
            "parameters": {
                "type": "object",
                "properties": {
                    "source": {
                        "type": "string",
                        "description": "Source folder path."
                    },
                    "destination": {
                        "type": "string",
                        "description": "Destination folder path."
                    }
                },
                "required": ["source", "destination"],
                "additionalProperties": False
            },
            "strict": True
        }
    },
]

def process_tool_calls(response, messages):
    """Process multiple tool calls and return the final response and updated messages"""
    # Get all tool calls from the response
    tool_calls = response.choices[0].message.tool_calls

    # Create the assistant message with tool calls
    assistant_tool_call_message = {
        "role": "assistant",
        "tool_calls": [
            {
                "id": tool_call.id,
                "type": tool_call.type,
                "function": tool_call.function,
            }
            for tool_call in tool_calls
        ],
    }

    # Add the assistant's tool call message to the history
    messages.append(assistant_tool_call_message)

    # Process each tool call and collect results
    tool_results = []
    for tool_call in tool_calls:
        # For functions with no arguments, use empty dict
        arguments = (
            json.loads(tool_call.function.arguments)
            if tool_call.function.arguments.strip()
            else {}
        )

        # Determine which function to call based on the tool call name
        if tool_call.function.name == "open_safe_url":
            result = open_safe_url(arguments["url"])
        elif tool_call.function.name == "get_current_time":
            result = get_current_time()
        
        # file_explorer_agent_tools    
        elif tool_call.function.name == "list_files":
            path = arguments.get("path", ".")
            result = list_files(path)
        elif tool_call.function.name == "file_exists":
            path = arguments.get("path", ".")
            result = file_exists(path)
        elif tool_call.function.name == "get_file_info":
            path = arguments.get("path", ".")
            result = get_file_info(path)
        
        # file_analyst_agent_tools 
        elif tool_call.function.name == "read_document":
            path = arguments.get("path", ".")
            result = read_document(path)
        elif tool_call.function.name == "read_excel":
            path = arguments.get("path", ".")
            result = read_excel(path)
        elif tool_call.function.name == "read_pdf":
            path = arguments.get("path", ".")
            result = read_pdf(path)
        elif tool_call.function.name == "read_word":
            path = arguments.get("path", ".")
            result = read_word(path)
        elif tool_call.function.name == "read_csv":
            path = arguments.get("path", ".")
            result = read_csv(path)
        
        # file_operator_agent_tools
        elif tool_call.function.name == "cut_file":
            source = arguments.get("source", ".")
            destination = arguments.get("destination", ".")
            result = cut_file(source,destination)
        elif tool_call.function.name == "copy_file":
            source = arguments.get("source", ".")
            destination = arguments.get("destination", ".")
            result = copy_file(source,destination)
        elif tool_call.function.name == "paste_file":
            source = arguments.get("source", ".")
            destination = arguments.get("destination", ".")
            result = paste_file(source,destination)
        elif tool_call.function.name == "rename_file":
            path = arguments.get("path", ".")
            new_name = arguments.get("new_name")
            result = rename_file(path, new_name)
        elif tool_call.function.name == "create_folder":
            path = arguments.get("path", ".")
            result = create_folder(path)
        elif tool_call.function.name == "copy_folder":
            source = arguments.get("source", ".")
            destination = arguments.get("destination", ".")
            result = copy_folder(source,destination)
        elif tool_call.function.name == "move_folder":
            source = arguments.get("source", ".")
            destination = arguments.get("destination", ".")
            result = move_folder(source,destination)
        else:
            # llm tried to call a function that doesn't exist, skip
            continue

        # Add the result message
        tool_result_message = {
            "role": "tool",
            "content": json.dumps(result),
            "tool_call_id": tool_call.id,
        }
        tool_results.append(tool_result_message)
        messages.append(tool_result_message)

    return messages


