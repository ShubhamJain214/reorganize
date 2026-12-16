import os
import json
import shutil
import hashlib
import tempfile
from datetime import datetime
from pathlib import Path
import pandas as pd
from pypdf import PdfReader
from docx import Document

from config import client, model
from config import YELLOW, RESET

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
# 9. CHECK FILE FOLDER EXISTS
# =====================================================
def file_exists(path: str) -> bool:
    """Check whether a file exists."""
    return os.path.isfile(path)

def folder_exists(path: str) -> bool:
    """Check whether a folder exists."""
    return os.path.isdir(path)


# =====================================================
# 10. GET FILE INFORMATION
# =====================================================
# def get_file_info(path: str) -> str:
#     """Get file metadata."""
#     try:
#         if not os.path.isfile(path):
#             return f"File not found: {path}"

#         stat = os.stat(path)

#         return (
#             f"File name: {os.path.basename(path)}\n"
#             f"Full path: {os.path.abspath(path)}\n"
#             f"Extension: {Path(path).suffix}\n"
#             f"Size: {stat.st_size} bytes\n"
#             f"Created: {datetime.fromtimestamp(stat.st_ctime)}\n"
#             f"Modified: {datetime.fromtimestamp(stat.st_mtime)}"
#         )

#     except Exception as e:
#         return f"Error: {e}"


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

def read_document(path: str) -> str:
    """Read a document based on its extension."""

    extension = Path(path).suffix.lower()

    readers = {
        ".txt": read_file_text,
        ".md": read_file_text,
        ".xlsx": read_excel,
        ".xls": read_excel,
        # ".pdf": read_pdf,
        ".docx": read_word,
        # ".csv": read_csv,
    }

    reader = readers.get(extension)

    if not reader:
        return f"Unsupported file format: {extension}"

    return reader(path)
    
# def read_pdf(path: str) -> str:
#     """Read text from a PDF file."""
#     try:
#         reader = PdfReader(path)
#         result = []

#         for page_num, page in enumerate(reader.pages, start=1):
#             result.append(
#                 f"\n--- Page {page_num} ---\n"
#                 + (page.extract_text() or "")
#             )

#         return "\n".join(result)

#     except Exception as e:
#         return f"Error: {e}"

# def read_csv(path: str) -> str:
#     """Read a CSV file."""
#     try:
#         return pd.read_csv(path).to_string(index=False)
#     except Exception as e:
#         return f"Error: {e}"

# =====================================================
# 2. COPY FILE
# =====================================================
def copy_file(source: str, destination: str, overwrite: bool = False) -> str:
    """Copy a file into the destination directory."""

    try:
        if not os.path.isfile(source):
            return f"Source file not found: {source}"

        os.makedirs(destination, exist_ok=True)

        target = os.path.join(destination, os.path.basename(source))

        if os.path.abspath(source) == os.path.abspath(target):
            return "Source and destination are the same."

        if os.path.exists(target):
            if not overwrite:
                return f"Destination already exists: {target}"

            if not os.path.isfile(target):
                return f"Destination is not a file: {target}"

        shutil.copy2(source, target)

        return f"File copied successfully: {target}"

    except Exception as e:
        return f"Copy failed: {e}"


# =====================================================
# 3. MOVE FILE
# =====================================================
def file_hash(path):
    """Calculate SHA256 checksum of a file."""
    sha256 = hashlib.sha256()

    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def move_file(source: str, destination: str, overwrite: bool = False) -> str:
    """Safely move a file: copy, verify, then delete source."""

    temp_path = None

    try:
        if not os.path.isfile(source):
            return f"Source file not found: {source}"

        os.makedirs(destination, exist_ok=True)

        target = os.path.join(destination, os.path.basename(source))

        # Prevent moving a file onto itself
        if os.path.abspath(source) == os.path.abspath(target):
            return "Source and destination are the same."

        if os.path.exists(target):
            if not overwrite:
                return f"Destination already exists: {target}"

            if not os.path.isfile(target):
                return f"Destination is not a file: {target}"

        # 1. Create temporary file in destination filesystem
        fd, temp_path = tempfile.mkstemp(dir=destination)
        os.close(fd)

        # 2. Copy file and metadata
        shutil.copy2(source, temp_path)

        # 3. Verify copied content using SHA256
        source_hash = file_hash(source)
        copied_hash = file_hash(temp_path)

        if source_hash != copied_hash:
            return "Verification failed. Original file retained."

        # 4. Publish destination
        if overwrite:
            os.replace(temp_path, target)
        else:
            # Prevent accidental overwrite
            os.link(temp_path, target)
            os.remove(temp_path)

        temp_path = None

        # 5. Delete source only after successful verification
        os.remove(source)

        return f"File moved successfully: {target}"

    except Exception as e:
        return f"Move failed: {e}. Original source retained if not deleted."

    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass

# =====================================================
# 4. PASTE FILE
# =====================================================
# def paste_file(source: str, destination_folder: str) -> str:
#     """Paste a file into a destination folder."""
#     try:
#         if not os.path.isfile(source):
#             return f"Source file not found: {source}"

#         os.makedirs(destination_folder, exist_ok=True)

#         destination = os.path.join(
#             destination_folder, os.path.basename(source)
#         )

#         if os.path.exists(destination):
#             return f"Destination already exists: {destination}"

#         shutil.copy2(source, destination)

#         return f"File pasted successfully: {destination}"

#     except Exception as e:
#         return f"Error: {e}"


# =====================================================
# 5. DELETE FILE
# =====================================================
# def delete_file(path: str, confirm: bool = False) -> str:
#     """Delete a file only after explicit confirmation."""
#     try:
#         if not confirm:
#             return "Deletion not performed. Explicit confirmation required."

#         if not os.path.isfile(path) and not os.path.islink(path):
#             return f"File not found: {path}"

#         os.remove(path)

#         return f"File deleted successfully: {path}"

#     except Exception as e:
#         return f"Error deleting file '{path}': {e}"


# =====================================================
# 6. RENAME FILE
# =====================================================
# def rename_file(path: str, new_name: str) -> str:
#     """Rename a file without overwriting an existing file."""
#     try:
#         if not os.path.isfile(path):
#             return f"File not found: {path}"

#         if os.path.basename(new_name) != new_name:
#             return "Error: Provide only a file name, not a path."

#         destination = os.path.join(
#             os.path.dirname(path), new_name
#         )

#         if os.path.exists(destination):
#             return f"Destination already exists: {destination}"

#         os.rename(path, destination)

#         return f"File renamed successfully: {destination}"

#     except Exception as e:
#         return f"Error: {e}"


# =====================================================
# 7. CREATE FOLDER
# =====================================================
def create_folder(path: str) -> str:
    """Create a new folder at the specified path."""
    try:
        if os.path.exists(path):
            return f"Path already exists: {path}"

        os.makedirs(path, exist_ok=False)

        return f"Folder created successfully: {path}"

    except Exception as e:
        return f"Error: {e}"

# =====================================================
# 11. COPY ENTIRE FOLDER
# =====================================================
def copy_folder(source: str, destination: str) -> str:
    """Copy an entire folder into the destination directory."""
    try:
        if not os.path.isdir(source):
            return f"Source folder not found: {source}"

        folder_name = os.path.basename(os.path.normpath(source))

        os.makedirs(destination, exist_ok=True)

        target = os.path.join(destination, folder_name)

        if os.path.exists(target):
            return f"Destination already exists: {target}"

        shutil.copytree(source, target)

        return f"Folder copied successfully: {target}"

    except Exception as e:
        return f"Error: {e}"


# =====================================================
# 12. MOVE ENTIRE FOLDER
# =====================================================
def move_folder(source: str, destination: str) -> str:
    """Move an entire folder into the destination directory."""
    try:
        if not os.path.isdir(source):
            return f"Source folder not found: {source}"

        folder_name = os.path.basename(os.path.normpath(source))

        if not folder_name:
            return "Cannot move a filesystem root directory."

        os.makedirs(destination, exist_ok=True)

        target = os.path.join(destination, folder_name)

        if os.path.exists(target):
            return f"Destination already exists: {target}"

        shutil.move(source, target)

        return f"Folder moved successfully: {target}"

    except Exception as e:
        return f"Error: {e}"


TOOL_WORKER = {
    "list_files": {"function": list_files,},
    "file_exists": {"function": file_exists,},
    "folder_exists":{"function": folder_exists},
    "read_document": {"function":read_document,},
    "read_excel": {"function": read_excel,},
    "read_word": {"function": read_word,},
    "move_file": {"function": move_file,},
    "copy_file": {"function": copy_file,},
    "create_folder": {"function": create_folder,},
    "copy_folder": {"function": copy_folder,},
    "move_folder": {"function": move_folder,},
}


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
            "name": "folder_exists",
            "description": "Check whether a directory exists at the specified path. Returns true if the directory exists, otherwise false. Does not modify any files or folders.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Full path of the directory to check."
                    }
                },
                "required": ["path"],
                "additionalProperties": False
            },
            "strict": True
        }
    },
    # {
    #     "type": "function",
    #     "function": {
    #         "name": "get_file_info",
    #         "description": "Get file metadata including name, full path, extension, size, creation time and modification time.",
    #         "parameters": {
    #             "type": "object",
    #             "properties": {
    #                 "path": {
    #                     "type": "string",
    #                     "description": "Path of the file."
    #                 }
    #             },
    #             "required": ["path"],
    #             "additionalProperties": False
    #         },
    #         "strict": True
    #     }
    # }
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
    # {
    #     "type": "function",
    #     "function": {
    #         "name": "read_pdf",
    #         "description": "Extract text from all pages of a PDF file.",
    #         "parameters": {
    #             "type": "object",
    #             "properties": {
    #                 "path": {
    #                     "type": "string",
    #                     "description": "Path to the PDF file."
    #                 }
    #             },
    #             "required": ["path"],
    #             "additionalProperties": False
    #         },
    #         "strict": True
    #     }
    # },
    # {
    #     "type": "function",
    #     "function": {
    #         "name": "read_csv",
    #         "description": "Read a CSV file and return its contents as text.",
    #         "parameters": {
    #             "type": "object",
    #             "properties": {
    #                 "path": {
    #                     "type": "string",
    #                     "description": "Path to the CSV file."
    #                 }
    #             },
    #             "required": ["path"],
    #             "additionalProperties": False
    #         },
    #         "strict": True
    #     }
    # },  
]

file_operator_agent_tools = [
    # {
    #     "type": "function",
    #     "function": {
    #         "name": "file_exists",
    #         "description": "Check whether a file exists at the specified path. Returns true or false.",
    #         "parameters": {
    #             "type": "object",
    #             "properties": {
    #                 "path": {
    #                     "type": "string",
    #                     "description": "Path of the file to check."
    #                 }
    #             },
    #             "required": ["path"],
    #             "additionalProperties": False
    #         },
    #         "strict": True
    #     }
    # },
    # {
    #     "type": "function",
    #     "function": {
    #         "name": "folder_exists",
    #         "description": "Check whether a directory exists at the specified path. Returns true if the directory exists, otherwise false. Does not modify any files or folders.",
    #         "parameters": {
    #             "type": "object",
    #             "properties": {
    #                 "path": {
    #                     "type": "string",
    #                     "description": "Full path of the directory to check."
    #                 }
    #             },
    #             "required": ["path"],
    #             "additionalProperties": False
    #         },
    #         "strict": True
    #     }
    # },
    {
        "type": "function",
        "function": {
            "name": "copy_file",
            "description": "Copy a file from the source file path into the destination directory. Creates the destination directory if it does not exist. Preserves the original filename. If the destination file exists, overwrite it only when overwrite is true.",
            "parameters": {
                "type": "object",
                "properties": {
                    "source": {
                        "type": "string",
                        "description": "Full path of the existing source file."
                    },
                    "destination": {
                        "type": "string",
                        "description": "Full path of the destination directory."
                    },
                    "overwrite": {
                        "type": "boolean",
                        "description": "Set true to replace an existing destination file. Set false to preserve the existing file."
                    }
                },
                "required": ["source", "destination", "overwrite"],
                "additionalProperties": False
            },
            "strict": True
        }
    },
    {
        "type": "function",
        "function": {
            "name": "move_file",
            "description": "Safely move a file from the source path into the destination directory. Copies the file first, verifies its content using SHA256, and deletes the original source only after successful verification. Creates the destination directory if it does not exist. Preserves the original filename. Replaces an existing destination file only when overwrite is true.",
            "parameters": {
                "type": "object",
                "properties": {
                    "source": {
                        "type": "string",
                        "description": "Full path of the existing source file to move."
                    },
                    "destination": {
                        "type": "string",
                        "description": "Full path of the destination directory."
                    },
                    "overwrite": {
                        "type": "boolean",
                        "description": "Set true to replace an existing destination file. Set false to preserve the existing file."
                    }
                },
                "required": ["source", "destination", "overwrite"],
                "additionalProperties": False
            },
            "strict": True
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_folder",
            "description": "Create a new folder at the specified full directory path. Automatically creates any missing parent directories. Does not overwrite or reuse an existing path.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Full directory path of the new folder to create, including its folder name."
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
            "name": "copy_folder",
            "description": "Copy an entire folder, including all its files and subfolders, into the destination directory. Creates the destination directory if it does not exist. Preserves the source folder name and does not overwrite existing folders.",
            "parameters": {
                "type": "object",
                "properties": {
                    "source": {
                        "type": "string",
                        "description": "Full path of the existing source folder."
                    },
                    "destination": {
                        "type": "string",
                        "description": "Full path of the parent directory where the source folder should be copied."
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
            "description": "Move an entire folder, including all its files and subfolders, into the destination parent directory. Creates the destination directory if it does not exist. Preserves the original folder name and does not overwrite existing folders.",
            "parameters": {
                "type": "object",
                "properties": {
                    "source": {
                        "type": "string",
                        "description": "Full path of the existing source folder to move."
                    },
                    "destination": {
                        "type": "string",
                        "description": "Full path of the parent directory where the source folder should be moved. The directory will be created if it does not exist."
                    }
                },
                "required": ["source", "destination"],
                "additionalProperties": False
            },
            "strict": True
        }
    },
    # {
    #     "type": "function",
    #     "function": {
    #         "name": "paste_file",
    #         "description": "Copy a source file into the destination folder. Does not overwrite existing files.",
    #         "parameters": {
    #             "type": "object",
    #             "properties": {
    #                 "source": {
    #                     "type": "string",
    #                     "description": "Path of the file to paste."
    #                 },
    #                 "destination_folder": {
    #                     "type": "string",
    #                     "description": "Folder where the file should be pasted."
    #                 }
    #             },
    #             "required": ["source", "destination_folder"],
    #             "additionalProperties": False
    #         },
    #         "strict": True
    #     }
    # },
    # {
    #     "type": "function",
    #     "function": {
    #         "name": "delete_file",
    #         "description": "Permanently delete a file at the specified path. Requires explicit confirmation before deletion. Does not delete folders.",
    #         "parameters": {
    #             "type": "object",
    #             "properties": {
    #                 "path": {
    #                     "type": "string",
    #                     "description": "Full path of the file to delete."
    #                 },
    #                 "confirm": {
    #                     "type": "boolean",
    #                     "description": "Must be true to authorize file deletion. Set to false if confirmation has not been provided."
    #                 }
    #             },
    #             "required": ["path", "confirm"],
    #             "additionalProperties": False
    #         },
    #         "strict": True
    #     }
    # },
    # {
    #     "type": "function",
    #     "function": {
    #         "name": "rename_file",
    #         "description": "Rename an existing file without overwriting another file.",
    #         "parameters": {
    #             "type": "object",
    #             "properties": {
    #                 "path": {
    #                     "type": "string",
    #                     "description": "Current path of the file."
    #                 },
    #                 "new_name": {
    #                     "type": "string",
    #                     "description": "New file name, including extension if required."
    #                 }
    #             },
    #             "required": ["path", "new_name"],
    #             "additionalProperties": False
    #         },
    #         "strict": True
    #     }
    # },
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

        if tool_call.function.name:
            print(f'{YELLOW}=========|ASSISTANT ||               |Tool Call: {tool_call.function.name} Arguments: {arguments}{RESET}')
            result = TOOL_WORKER[tool_call.function.name]["function"](**arguments)
            print(f'{YELLOW}=========|TOOL      ||               |Tool Result: {json.dumps(result)[:100]}{RESET}')
        else:
            continue

        # Add the result message
        tool_result_message = {
            "role": "tool",
            "content": json.dumps(result),
            "tool_call_id": tool_call.id,
        }
        # tool_results.append(tool_result_message)
        messages.append(tool_result_message)

    return messages


