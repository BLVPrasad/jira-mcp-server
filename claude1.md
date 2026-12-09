# claude1.md

## Model Selection & Token Optimization

### Default Model
**Always use Claude Haiku** for all prompts in this session.
- Model ID: `claude-haiku-4-5-20251001`
- Context window: 200K tokens
- Faster inference and lower cost per token vs. larger models
- Ideal for MCP server interactions and Jira API integrations

---

## Token Optimization Strategies

Token optimization should be considered rigorously for every prompt and interaction. Apply these best practices:

### 1. **Prompt Engineering**
- **Remove redundancy**: Strip unnecessary explanations, examples, or context from prompts
- **Use concise language**: Prefer "Create Jira issue" over "I need you to create a new issue in the Jira system"
- **Specify output format upfront**: Use structured formats (JSON, markdown lists, tables) to reduce verbose responses
- **Provide only necessary context**: Exclude unrelated project details, historical discussions, or side notes
- **Use system-level constraints**: Instead of repeating "keep responses short" in every prompt, state it once at the session start

### 2. **Input Compression**
- **Batch requests**: Combine multiple operations into one prompt when related (e.g., "Create 3 issues, update 2 others")
- **Summarize error logs**: Extract key lines from stack traces rather than pasting the entire log
- **Reference external resources**: Point to file paths/URLs instead of copying full content inline
- **Use shorthand notation**: `KAN-123` instead of "the issue with key KAN-123", `ADF` instead of "Atlassian Document Format"
- **Eliminate formatting overhead**: Use plain text or minimal markdown; avoid excessive headers or whitespace

### 3. **Output Optimization**
- **Request compressed formats**: Ask for JSON/CSV/TSV instead of narrative prose for data
- **Set response length constraints**: "Limit to 1-2 sentences" or "Output: single JSON object only"
- **No explanatory preamble**: Request direct answers without "Here's what I did..." prefaces
- **Structured responses**: Use bullet points, tables, or lists instead of paragraphs
- **Stop generation early**: Specify "no examples, no disclaimers, no follow-up questions"

### 4. **Caching & Reuse** (when available)
- **Cache static config**: `.env` file content, API documentation, Jira workflow definitions
- **Reuse system prompts**: Define token-heavy constraints once per session
- **Save token counts**: Use [token_audit.py](token_audit.py) to identify and exclude high-token-overhead files
- **Version stable context**: Keep CLAUDE.md and API specs in a static "reference" section

### 5. **API & Tool Efficiency**
- **Minimize tool calls**: Batch Jira API operations per tool invocation
- **Use efficient JQL**: Filter issues at query time rather than post-processing results
- **Avoid redundant fetches**: Cache issue details; don't re-fetch the same issue multiple times
- **Pre-validate inputs**: Check issue keys/status names before tool calls to avoid failed roundtrips
- **Combine read + write**: Fetch issue state and update in the same logical operation when possible

### 6. **Context Window Management**
- **Archive old messages**: Remove completed tasks from active conversation history
- **Summarize long discussions**: Replace multi-turn debugging with a single summary paragraph
- **Use external storage**: Save large outputs (reports, logs, token audits) to files instead of keeping in conversation
- **Exclude test output**: Don't paste test results, CI logs, or verbose debug output unless directly relevant
- **Keep CLAUDE.md focused**: Trim outdated or low-value project notes

### 7. **File & Code Handling**
- **Read only what's needed**: Use `offset` + `limit` in Read tool to extract specific line ranges
- **Grep before reading**: Search for a symbol first; read only the relevant file
- **Avoid re-reading**: Cache the Read result; don't re-read the same file in one session
- **Skip auto-generated files**: Exclude `node_modules/`, `dist/`, `__pycache__/`, venv files
- **Trim test files**: If reading tests, extract only the relevant test cases

### 8. **Jira-Specific Optimizations**
- **Use issue keys as references**: Store `KAN-123` rather than full issue object in context
- **Pre-fetch once**: Load parent + subtask tree once, reuse throughout session
- **ADF reuse patterns**: Define common ADF structures (paragraph, link, code) once, reference by name
- **Batch transitions**: Group status updates into a single script or loop
- **Query results limit**: Use `maxResults` parameter in JQL to limit unnecessary data transfer

### 9. **Script & Automation Efficiency**
- **Use [check_issues.py](check_issues.py)**: Run once, store result, reference by line instead of re-running
- **Use [token_audit.py](token_audit.py)**: Identify token-heavy files; exclude them from prompts
- **Pre-build payloads**: Construct complex Jira API requests (ADF, transitions) as templates
- **Async operations**: Batch server.py tool calls rather than sequential single-tool prompts

### 10. **Session-Level Best Practices**
- **State constraints upfront**: In first prompt, list all token-optimization rules for this session
- **Use abbreviations**: Define short codes for repeated concepts (e.g., `PROJ=JIRA_PROJECT_KEY`, `ADF=Atlassian Document Format`)
- **Avoid "explain your reasoning"**: Request only actions and results, not explanations
- **No meta-commentary**: Skip "Let me think about this..." or "Here's my analysis..."
- **Chainable outputs**: Format responses to feed directly into next prompt without re-formatting

---

## Token Budget Guidelines

Given the 200K context window and Haiku's lower token cost:
- **Reserve 20K tokens** for system messages, CLAUDE.md, and API reference
- **Reserve 30K tokens** for Jira API responses and error messages
- **Use 150K tokens** for active prompt/response work
- **Monitor token growth**: Use `token_audit.py` weekly to track file-size drift

---

## Example: Optimized Prompts

### ❌ Unoptimized (high token cost)
```
I would really appreciate it if you could help me with the following task. 
I need to create a new Jira issue in our project. The issue should be a Task type 
and I'd like the summary to be "Implement token caching" and the description should 
explain what token caching is and why it's important for our MCP server. 
Can you walk me through the process and explain each step?
```

### ✅ Optimized (low token cost)
```
Create Jira issue: type=Task, summary="Implement token caching", desc="Token caching for MCP server". 
Return: {issue_key, url}.
```

---

## Checklist: Apply Before Every Prompt

- [ ] Remove sentences that don't add information
- [ ] Replace long prose with structured formats (JSON, lists, tables)
- [ ] Batch related operations into one prompt
- [ ] Reference files by path instead of pasting content
- [ ] Set explicit response constraints (length, format, no preamble)
- [ ] Check `token_audit.py` for context-heavy files to exclude
- [ ] Use issue keys (`KAN-123`) instead of full issue objects
- [ ] Combine multiple tool calls into one logical operation

---

## Related Files

- [CLAUDE.md](CLAUDE.md) — Architecture & setup reference
- [check_issues.py](check_issues.py) — Efficient issue listing
- [token_audit.py](token_audit.py) — Token footprint analysis
- [server.py](server.py) — MCP server (main runtime)
- [.vscode/mcp.json](.vscode/mcp.json) — VS Code integration
