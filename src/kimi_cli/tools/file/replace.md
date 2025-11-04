Replace specific strings within a specified file.

**Parameters:**
- `path`: Absolute path to the file
- `edit`: EITHER a single edit object OR an array of edit objects (NOT a string!)
  - Each edit object has:
    - `old`: The string to find and replace
    - `new`: The replacement string  
    - `replace_all`: (optional) Replace all occurrences (default: false)

**Examples:**

Single edit:
```json
{
  "path": "/path/to/file.py",
  "edit": {
    "old": "old_function_name",
    "new": "new_function_name",
    "replace_all": true
  }
}
```

Multiple edits:
```json
{
  "path": "/path/to/file.py",
  "edit": [
    {
      "old": "import old_module",
      "new": "import new_module"
    },
    {
      "old": "def old_func():",
      "new": "def new_func():"
    }
  ]
}
```

**IMPORTANT:** The `edit` parameter must be a JSON object or array, NOT a JSON string!

**Tips:**
- Only use this tool on text files.
- Multi-line strings are supported.
- Can specify a single edit or a list of edits in one call.
- You should prefer this tool over WriteFile tool and Bash `sed` command.
