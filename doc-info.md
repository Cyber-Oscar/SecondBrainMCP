# GenAI Toolbox Configuration Reference

Summary of configuration options for `tools.yaml` based on official documentation.

## Multi-document Structure
The `tools.yaml` file can contain multiple sections separated by `---`. Each section is identified by a `kind` field.

Supported `kind` values:
- `sources`: Defines data sources.
- `tools`: Defines individual tools.
- `toolsets`: Groups tools together.
- `prompts`: Defines reusable prompt templates.
- `embeddingModels`: Defines text embedding configurations.

---

## Sources (`kind: sources`)
Defines the connection parameters for databases.

### SQLite Source
- **type**: `sqlite`
- **database**: Path to the `.db` file (e.g., `"dbs/testdb.db"`) or `":memory:"` for an in-memory database.
- **Example**:
```yaml
kind: sources
name: my-sqlite-db
type: sqlite
database: "dbs/testdb.db"
```

### PostgreSQL / AlloyDB Source
- **type**: `postgres` (or `alloydb`)
- **host**: Database host.
- **port**: Database port.
- **database**: Database name.
- **user**: Username.
- **password**: Password.

---

## Tools (`kind: tools`)
Defines actions the agent can take.

### SQLite Execute SQL
- **type**: `sqlite-execute-sql`
- **source**: Name of a defined SQLite source.
- **description**: Tool description for the LLM.
- **Example**:
```yaml
kind: tools
name: execute_sql_tool
type: sqlite-execute-sql
source: my-sqlite-db
description: "Use this tool to execute a SQL statement."
```

### SQLite Query (`sqlite-sql`)
- **type**: `sqlite-sql`
- **source**: Name of a defined SQLite source.
- **statement**: SQL statement with `?` for positional parameters or `{{.var}}` for template parameters.
- **parameters**: List of input parameters.
- **templateParameters**: List of parameters for structural changes (e.g., table names).
- **Example**:
```yaml
kind: tools
name: search-users
type: sqlite-sql
source: my-sqlite-db
description: "Search users by name"
statement: "SELECT * FROM users WHERE name LIKE ?"
parameters:
  - name: name
    type: string
    description: "The name to search for"
```

---

## Prompts (`kind: prompts`)
Templates for reusable interactions.

- **messages**: List of message objects (`role`, `content`).
- **arguments**: List of parameters to interpolate into `{{.arg_name}}`.
- **Example**:
```yaml
kind: prompts
name: code_review
messages:
  - content: "Review this: {{.code}}"
arguments:
  - name: code
    description: "The code to review"
```

---

## Embedding Models (`kind: embeddingModels`)
Configuration for vector search.

- **type**: `gemini`
- **model**: Gemini model ID (e.g., `gemini-embedding-001`).
- **apiKey**: Optional API key (prefers ADC).
- **dimension**: Number of output dimensions.
- **Example**:
```yaml
kind: embeddingModels
name: gemini-model
type: gemini
model: gemini-embedding-001
dimension: 768
```

---

## Toolsets (`kind: toolsets`)
Groups tools into logical sets.

- **tools**: List of tool names.
- **Example**:
```yaml
kind: toolsets
name: my_set
tools:
  - search-users
  - execute_sql_tool
```
