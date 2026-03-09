# GenAI Toolbox Configuration Reference (Updated March 2026)

Summary of configuration options for `tools.yaml` and MCP connection based on official documentation from **MCP Toolbox for Databases**.

## Project Overview & Naming
The project has been renamed from **Gen AI Toolbox for Databases** to **MCP Toolbox for Databases** to better align with the Model Context Protocol (MCP).

---

## CLI Usage & Flags
The server can be started using the `toolbox.exe` binary.

- **`--tools-file <path>`**: (Default: `tools.yaml`) Path to the configuration file.
- **`--tools-folder <path>`**: Directory path containing YAML tool configuration files. All `.yaml` and `.yml` files will be merged.
- **`--ui`**: Starts the server with a built-in UI for testing and debugging.
- **`--stdio`**: Listens via MCP Standard Input/Output. Debug and info logs are not supported in this mode.
- **`--prebuilt <type>`**: Use a prebuilt tool configuration (e.g., `sqlite`, `postgres`, `mysql`).
- **`--disable-reload`**: Disables the automatic reloading of the configuration file.
- **`--port <number>`**: (Default: `5000`) Port for the UI/API.

---

## Model Context Protocol (MCP) Connection

### Connection via Standard Input/Output (stdio)
To use Toolbox as an MCP server via stdio:
```powershell
./toolbox --stdio --tools-file tools.yaml
```

### Connection via HTTP (SSE)
Add this to your MCP client configuration:
```json
{
  "mcpServers": {
    "toolbox": {
      "type": "sse",
      "url": "http://127.0.0.1:5000/mcp/sse"
    }
  }
}
```

---

## IDE & Gemini CLI Integration

### Gemini CLI Configuration
Gemini CLI can connect to Toolbox using a `.mcp.json` file in the project root.

**Example for SQLite:**
```json
{
  "mcpServers": {
    "sqlite": {
      "command": "./PATH/TO/toolbox",
      "args": ["--prebuilt", "sqlite", "--stdio"],
      "env": {
        "SQLITE_DATABASE": "./dbs/my-database.db"
      }
    }
  }
}
```

### Supported Clients
- Claude Code / Desktop
- Cursor / Windsurf
- VS Code (Copilot / Cline)
- Gemini CLI / Gemini Code Assist

---

## Configuration Structure (`tools.yaml` / `configs/`)

### Sources (`kind: sources`)
- **type**: `sqlite`
- **database**: Path to the `.db` file.
- **Environment Variables**: Supported via `${VAR_NAME}`.

### Tools (`kind: tools`)
- **`sqlite-sql`**: Custom SQL tools with `statement`. Use `parameters` for `?` bindings and `templateParameters` for `{{.var}}` structural injections.
- **`sqlite-execute-sql`**: Prebuilt generic SQL executor (used for DDL like CREATE/DROP).

### Prompts (`kind: prompts`)
Used for complex workflows or wrapping external scripts. Support full templating.

---

## SQLite Best Practices
- **Data Types**: `INTEGER`, `REAL`, `TEXT`, `BLOB`.
- **Primary Keys**: `id INTEGER PRIMARY KEY AUTOINCREMENT`.
- **Dynamic DBs**: Use `--tools-folder` to load auto-generated source files.
