# Library Assistant with Tools and Structured Output

A Python terminal application using NVIDIA's hosted `openai/gpt-oss-20b` endpoint, two local JSON-backed Python tools (`find_book` and `check_availability`), and a Pydantic-validated structured `LibraryResponse`.

## Project Structure

- `app.py` — Fixed two-stage workflow orchestration (`find_book` → optional `check_availability` → structured `LibraryResponse`), validation, and controlled error handling
- `tools.py` — `find_book`, `check_availability`, OpenAI tool JSON schemas, and explicit `ALLOWED_TOOLS` dispatch map
- `schemas.py` — `ConnectionResult` and `LibraryResponse` Pydantic v2 models (`extra="forbid"`)
- `check_connection.py` — Connectivity test against NVIDIA `openai/gpt-oss-20b`
- `check_structured_output.py` — Structured-output (`response_format=ConnectionResult`) compatibility test
- `books.json` — Local library catalog (`B001`, `B002`, `B003`)
- `test_library_assistant.py` — Local tool tests and simulated workflow/failure test suite
- `.env.example` — Environment variable template (never commit `.env` or real keys)

## Installation

In Windows PowerShell:

```powershell
cd c:\Geeks\Week9\Day2\library-assistant
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and set your private `NVIDIA_API_KEY`:

```env
NVIDIA_API_KEY=PASTE_YOUR_NVIDIA_KEY_HERE
BASE_URL=https://integrate.api.nvidia.com/v1
MODEL=openai/gpt-oss-20b
```

## Running Checks and Application

1. **Check NVIDIA connection**:
   ```powershell
   .\.venv\Scripts\python.exe check_connection.py
   ```
2. **Check structured-output compatibility**:
   ```powershell
   .\.venv\Scripts\python.exe check_structured_output.py
   ```
3. **Run the Library Assistant**:
   ```powershell
   .\.venv\Scripts\python.exe app.py
   ```
4. **Run the local & simulated test suite**:
   ```powershell
   .\.venv\Scripts\python.exe test_library_assistant.py
   ```

## Connection & Structured-Output Compatibility Status

- **Offline/Local Environment Note:** Live NVIDIA endpoint verification (`check_connection.py` and `check_structured_output.py`) requires a personal `NVIDIA_API_KEY` in `.env` and outbound access to `https://integrate.api.nvidia.com/v1`. Run those two scripts after adding your key to record your live endpoint result.

## Test Table (Local Tool & Simulated Client Verification)

> Note: The workflow tests below were verified using `test_library_assistant.py` with local `books.json` / tool execution and a simulated OpenAI client (`FakeOpenAIClient`), as no live `NVIDIA_API_KEY` is stored in this repository.

| Test | Input / Condition | Tools Called | Expected Outcome | Actual Outcome | Result |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Available book | `"Is Python Basics available?"` | `find_book`, `check_availability` | `B001`, `available`, 3 copies | `B001`, `available`, 3 copies | Pass (simulated) |
| No copies | `"Can I borrow Introduction to AI?"` | `find_book`, `check_availability` | `B002`, `unavailable` | `B002`, `unavailable` | Pass (simulated) |
| Another available book | `"Do you have Learning Databases?"` | `find_book`, `check_availability` | `B003`, `available` | `B003`, `available` | Pass (simulated) |
| Unknown book | `"Is Advanced Robotics available?"` | `find_book` only | `not_found`, `book_id: null` | `not_found`, `book_id: null` | Pass (simulated) |
| Capitalization | `"Is python basics available?"` | `find_book`, `check_availability` | Matches `Python Basics` (`B001`) | Matches `Python Basics` (`B001`) | Pass (simulated) |
| File failure (simulated) | Missing `books.json` path | `find_book` (caught error) | Controlled `error`, no invented result | `status: "error"`, `book_id: null` | Pass (simulated) |
| Invalid tool request (simulated) | Unknown function / mismatched `book_id` | Rejected before execution | Request rejected; no unauthorized execution | Controlled `error`; `check_availability` not executed | Pass (simulated) |
| Invalid final JSON / mismatch (simulated) | `parsed=None` or contradicting `status` | `find_book`, `check_availability` | Validation failure handled clearly | Controlled `error` returned | Pass (simulated) |

### Sample Simulated Execution Log (`"Is Python Basics available?"`)

```json
[
  {
    "stage": "A",
    "tool": "find_book",
    "args": {"title": "Python Basics"},
    "result": {"found": true, "book_id": "B001", "title": "Python Basics"}
  },
  {
    "stage": "B",
    "tool": "check_availability",
    "args": {"book_id": "B001"},
    "result": {"book_id": "B001", "available_copies": 3}
  },
  {
    "stage": "final",
    "outcome": "ok",
    "status": "available"
  }
]
```

## Reflection Questions

1. **Why does defining a tool not execute it?**
   Defining a tool in `tools=[...]` only sends its JSON schema to the model so the model knows what function signatures exist. The model cannot access your filesystem or run Python code; it can only emit a structured request (`tool_calls`) asking your Python application to run that function.

2. **Why must a tool result include the matching `tool_call_id`?**
   The `tool_call_id` links each `{ "role": "tool", ... }` message back to the exact assistant `tool_calls` entry it answers, allowing the API and model to match results to calls accurately when maintaining conversation state.

3. **How do `tools` and `response_format` serve different purposes?**
   `tools` lets the model request external actions or data lookups from your application during intermediate steps, whereas `response_format` constrains the model's final assistant output to conform to a strict JSON schema (`LibraryResponse`) validated by Pydantic.

4. **Why do we validate the final status against the tool results?**
   Pydantic validates data types and allowed enum values (`available`, `unavailable`, `not_found`, `error`), but it cannot verify truth. Code-level consistency checks ensure the model did not claim `"available"` for 0 copies, invent a different `book_id`, or misstate the copy count returned by `check_availability`.

5. **Which decisions in your application are controlled by Python?**
   Python controls the stage sequence (`find_book` first, then `check_availability` only if `found == true`), the forced `tool_choice` per stage, the maximum of two tool rounds, function allowlist validation, `book_id` matching between Stage A and Stage B, semantic consistency checks on the final `LibraryResponse`, and controlled error fallbacks.
