import os

def write_file(working_directory: str, file_path: str, content: str) -> str:
    try:
        dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(dir_abs, file_path))
        # Will be True or False
        valid_target_dir = os.path.commonpath([dir_abs, target_file]) == dir_abs

        if not valid_target_dir:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

        if os.path.isdir(target_file):
            return f'Error: Cannot write to "{file_path}" as it is a directory'

        os.makedirs(os.path.dirname(target_file), exist_ok=True)

        with open(target_file, "w") as f:
            f.write(content)

        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'

    except Exception as e:
        return f"Error: {e}"

schema_write_file = {
    "type": "function",
    "function": {
        "name": "write_file",
        "description": "Creates or overwrites a file with new text.",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the file to write, relative to working directory. For example, lorem.txt"
                },
                "content": {
                    "type": "string",
                    "description": "The content to write to the file, replacing any existing contents. For example 'Hello, world!'"
                },
            },
            "required": ["file_path", "content"],
        },
    }
}
