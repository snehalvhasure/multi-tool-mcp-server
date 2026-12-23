# Multi Tool MCP Server

A Model Context Protocol (MCP) server built with Python and FastMCP. It gives Claude
Desktop two tools it can call over the stdio transport.

| Tool | What it does | Input |
|---|---|---|
| `roll_dice` | Rolls a six-sided dice `n` times and returns the results | `n` (default 1) |
| `multiply_numbers` | Multiplies two numbers | `a`, `b` |

## Contents

- [What is MCP?](#what-is-mcp)
- [How it works](#how-it-works)
- [Requirements](#requirements)
- [Setup](#setup)
- [Connecting by editing the config file](#connecting-by-editing-the-config-file)
- [Usage](#usage)
- [Understanding the code](#understanding-the-code)
- [Project structure](#project-structure)
- [Essential things to know](#essential-things-to-know)
- [Troubleshooting](#troubleshooting)
- [Real-world applications](#real-world-applications)
- [Limitations and future improvements](#limitations-and-future-improvements)

## What is MCP?

The Model Context Protocol (MCP) is an open standard for connecting AI applications
to external tools and data. A language model produces text; it cannot run your code
or reach your systems by itself. An MCP server offers those abilities in a standard
way, so one server can work with any client that supports MCP, without writing a
separate integration for each.

| Term | Meaning | In this project |
|---|---|---|
| Host | The AI application the user talks to | Claude Desktop |
| Client | The part of the host that speaks MCP to a server | Built into Claude Desktop |
| Server | A program that offers capabilities | This Python project |
| Tool | A function the model can ask to run | `roll_dice`, `multiply_numbers` |
| Resource | Data a server makes available to read | Not used |
| Prompt | A reusable prompt template from a server | Not used |
| Transport | How client and server exchange messages | stdio |

## How it works

```
You -> Claude Desktop (model + MCP client) <-- stdio --> MCP server (Python)
```

1. Claude Desktop reads its config file and starts the server.
2. It asks the server which tools it has.
3. You ask a question.
4. The model decides whether a tool is needed and chooses the arguments.
5. Claude Desktop sends the tool call to the server, after your approval if asked.
6. The server runs the Python function and returns the result.
7. The model uses the result to write its answer.

## Requirements

- Windows 10 or 11
- [uv](https://docs.astral.sh/uv/) (manages Python and the dependencies)
- [Claude Desktop](https://claude.com/download), signed in and opened at least once
- [Git](https://git-scm.com/downloads), to download the project
- VS Code (optional)

## Setup

Run all commands in **PowerShell**. If your terminal is Command Prompt, type
`powershell` first.

### 1. Install uv

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Close and reopen the terminal, then check:

```powershell
uv --version
```

### 2. Download the project

Replace the link with this repository's address.

```powershell
git clone https://github.com/YOUR-USERNAME/Multi_Tool_MCP_Server.git
cd Multi_Tool_MCP_Server
```

### 3. Install dependencies

```powershell
uv sync
```

### 4. Check that the server starts

```powershell
uv run fastmcp run src\multi_tool_mcp_server\__init__.py
```

The server waits for a client, so nothing more happens. Press `Ctrl + C` to stop it.

### 5. Register the server with Claude Desktop

Run these one line at a time, from the project's main folder:

```powershell
$p = "$env:LOCALAPPDATA\Packages\Claude_pzs8sxrjxfjjc\LocalCache\Roaming\Claude"
```

```powershell
if (!(Test-Path $p)) { $p = "$env:APPDATA\Claude" }
```

```powershell
uv run fastmcp install claude-desktop src\multi_tool_mcp_server\__init__.py --config-path "$p"
```

You should see `Successfully installed 'Multi Tool MCP Server'`.

### 6. Restart Claude Desktop

Quit it completely (menu at the top left, then **File > Exit**) and open it again.

## Connecting by editing the config file

Use this instead of step 5 if the install command fails.

1. In PowerShell, after setting `$p` as in step 5, run
   `notepad "$p\claude_desktop_config.json"`
2. Add the server, using your own folder path. Backslashes must be doubled.

```json
{
  "mcpServers": {
    "Multi Tool MCP Server": {
      "command": "uv",
      "args": [
        "--directory",
        "C:\\path\\to\\Multi_Tool_MCP_Server",
        "run",
        "fastmcp",
        "run",
        "src\\multi_tool_mcp_server\\__init__.py"
      ]
    }
  }
}
```

3. If the file already has `mcpServers`, add only the new entry inside it.
4. Save, then quit and reopen Claude Desktop.

If `uv` is not found, run `(Get-Command uv).Source` and use that full path as `command`.

## Usage

Start a new chat in Claude Desktop and try:

- `Roll a dice 3 times using Multi Tool MCP Server`
- `Multiply 25 and 4 using Multi Tool MCP Server`
- `Roll a dice twice and multiply the two results`

Allow the tool if asked. Claude starts the server itself, so you don't need to keep
a terminal open.

## Understanding the code

| Code | What it does |
|---|---|
| `FastMCP(name=...)` | Creates the server and gives it a name |
| `@mcp.tool` | Registers a function as a tool |
| Type hints (`n: int`, `a: float`) | Tell the client what type each input must be |
| Docstring | Describes the tool, so the model knows when to use it |
| `random.randint(1, 6)` | Gives a whole number from 1 to 6 |
| `mcp.run()` | Starts the server, using stdio by default |
| `if __name__ == "__main__":` | Runs `main()` when the file is executed directly |

## Project structure

```
Multi_Tool_MCP_Server/
├── src/
│   └── multi_tool_mcp_server/
│       └── __init__.py      # server and tools
├── pyproject.toml           # project details and dependencies
├── uv.lock                  # exact dependency versions
└── README.md
```

## Essential things to know

- **The model chooses, the server executes.** The model never runs the code itself.
- **Names and docstrings matter.** Unclear descriptions lead to wrong tool choices.
- **Do not use `print()` in a stdio server.** Standard output carries protocol
  messages. Send logs to standard error instead.
- **Only add servers you trust.** A local server can run code with your permissions.
- **Treat tool inputs as untrusted.** Check them before using them.
- **Keep secrets out of the code.** Never commit API keys or passwords.
- **Restart after changes.** Claude Desktop must be restarted to reload the server.

## Troubleshooting

| Problem | Fix |
|---|---|
| `'$p' is not recognized` | You are in Command Prompt. Type `powershell` first |
| `uv` is not recognized | Reopen the terminal or restart the computer |
| Config directory not found | Open Claude Desktop once, then repeat step 5 |
| Tools don't appear | Quit Claude fully and reopen it |
| Moved the project folder | Repeat step 5, because the config stores the full path |

## Real-world applications

The same pattern works when the functions connect to real systems. These are ideas,
not features of this project.

| Problem | Possible tools |
|---|---|
| Support staff search many systems for one order | `get_order_status`, `create_ticket` |
| Analysts wait for simple data reports | `run_readonly_query`, `summarise_sales` |
| Developers check logs and builds by hand | `search_logs`, `get_build_status` |
| Students lose track of deadlines | `list_assignments`, `add_reminder` |
| Staff cannot find company policies | `search_documents`, `get_document` |

How to approach a real problem:

1. Find a repetitive task that needs live data or an action.
2. List the few actions it requires.
3. Write one small, clearly described tool for each.
4. Give each tool only the access it needs, starting with read-only.
5. Add input checks, error handling, logging and tests.
6. Ask for human approval before anything that changes or deletes data.
7. For a shared team server, use the Streamable HTTP transport with authentication.

## Limitations and future improvements

- `n` has no limits: zero or negative gives an empty list, and a very large value
  can slow the server. Add a range check.
- There is no logging, error handling or automated testing yet.
- The server only runs locally.
- Possible next tools: calculator operations, current time, unit conversion.

To add a tool, write a function with type hints and a docstring, put `@mcp.tool`
above it, and restart Claude Desktop.

## Authour

Full Stack Developer | AI & Machine Learning Enthusiast | Master's Aspirant in Information Technology