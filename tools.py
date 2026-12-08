import os
import json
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

file_explorer_agent_tools = [
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List files and folders in a directory.",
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


