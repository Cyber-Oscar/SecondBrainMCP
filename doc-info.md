# GenAI Toolbox Configuration Reference (Updated March 2026)

Summary of configuration options for `tools.yaml` based on official documentation from **MCP Toolbox for Databases** (formerly GenAI Toolbox).

## Project Overview & Naming
The project has been renamed from **Gen AI Toolbox for Databases** to **MCP Toolbox for Databases** to better align with the Model Context Protocol (MCP). It supports the **Configuration File v2** format.

---

## CLI Usage & Flags
The server can be started using `npx @toolbox-sdk/server` or by running the `toolbox.exe` binary.

- **`--tools-file <path>`**: (Default: `tools.yaml`) Path to the configuration file.
- **`--ui`**: Starts the server with a built-in UI for testing and debugging.
- **`--disable-reload`**: Disables the automatic reloading of the configuration file when changes are detected.
- **`--port <number>`**: (Default: `5000`) Port for the UI/API.
- **`--address <ip>`**: (Default: `127.0.0.1`) Address to bind the server to.

---

## Configuration Structure (`tools.yaml`)
The file uses a multi-document structure separated by `---`.

### Common Properties
- **`kind`**: Section type (`sources`, `tools`, `toolsets`, `prompts`, `embeddingModels`).
- **`name`**: Unique identifier for the section.
- **`description`**: Semantic description for the LLM to understand the purpose of the tool/prompt.

### Environment Variables
Variables can be injected using the syntax:
- `${VAR_NAME}`: Required variable.
- `${VAR_NAME:default_value}`: Variable with a fallback.

---

## Sources (`kind: sources`)
Defines the connection parameters for various database engines.

### SQLite Source
- **type**: `sqlite`
- **database**: Path to the `.db` file or `":memory:"`.
- **Example**:
```yaml
kind: sources
name: my-sqlite-db
type: sqlite
database: "dbs/testdb.db"
```

### Other Supported Sources
- **PostgreSQL / AlloyDB**: `type: postgres` | `alloydb`
- **MySQL / MariaDB**: `type: mysql` | `mariadb`
- **BigQuery**: `type: bigquery`
- **Spanner**: `type: spanner`
- **Firestore**: `type: firestore`
- **MongoDB**: `type: mongodb`
- **Redis / Valkey**: `type: redis` | `valkey`
- **Cassandra**: `type: cassandra`
- **ClickHouse**: `type: clickhouse`
- **Oracle / SQL Server**: `type: oracle` | `mssql`

---

## Tools (`kind: tools`)
Defines the actions an agent can perform.

### Tool Types
- **`*-execute-sql`**: Prebuilt tools for prototyping (e.g., `sqlite-execute-sql`). Executes a single SQL statement.
- **`*-sql`**: Custom SQL tools for production (e.g., `sqlite-sql`). Uses `statement` for the query.
- **`http`**: Executes an HTTP request to an external API.

### Tool Security & Parameters
- **`parameters`**: List of inputs (`name`, `type`, `description`).
- **`validation`**: Constraints for parameters.
    - `allowedValues` / `excludedValues`: List of values.
    - `minValue` / `maxValue`: For numeric types.
- **`escape`**: Defines how to escape `{{.variable}}` placeholders in the `statement`.
    - Options: `single-quotes`, `double-quotes`, `backticks`, `square-brackets`.

### SQLite Tools Example
```yaml
kind: tools
name: update-user-email
type: sqlite-sql
source: my-sqlite-db
description: "Update a user's email by ID."
statement: "UPDATE users SET email = ? WHERE id = ?"
parameters:
  - name: email
    type: string
    description: "New email address."
  - name: id
    type: integer
    description: "User unique ID."
```

---

## Prompts (`kind: prompts`)
Defines reusable interaction templates. In **SecondBrain**, these are often used as wrappers for external PowerShell or Python scripts.

- **`messages`**: List of message roles (`user`, `assistant`) and content.
- **`arguments`**: Parameters interpolated via `{{.arg_name}}`.

---

## Toolsets (`kind: toolsets`)
Groups tools into logical collections.

- **`tools`**: List of tool names to include in the set.

---

## Embedding Models (`kind: embeddingModels`)
Configuration for text-to-vector transformation, primarily for vector search capabilities (supported by AlloyDB, BigQuery, etc.).

- **`type`**: Model provider (e.g., `gemini`).
- **`model`**: Model ID (e.g., `gemini-embedding-001`).
- **`dimension`**: Output vector size.
