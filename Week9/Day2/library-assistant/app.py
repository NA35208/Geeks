import json
import os
import re
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI

from schemas import LibraryResponse
from tools import (
    ALLOWED_TOOLS,
    check_availability_tool,
    find_book_tool,
)

MAX_TOOL_ROUNDS = 2


def _build_error_response(book_title: str, message: str, book_id: str | None = None) -> LibraryResponse:
    return LibraryResponse(
        book_title=book_title or "Unknown",
        book_id=book_id,
        status="error",
        message=message,
    )


def _assistant_tool_call_message(message: Any) -> dict[str, Any]:
    tool_calls_payload = []
    for tc in message.tool_calls:
        tool_calls_payload.append(
            {
                "id": tc.id,
                "type": "function",
                "function": {
                    "name": tc.function.name,
                    "arguments": tc.function.arguments,
                },
            }
        )
    return {
        "role": "assistant",
        "content": message.content or "",
        "tool_calls": tool_calls_payload,
    }


def _parse_single_tool_call(
    message: Any, expected_name: str, required_key: str
) -> tuple[Any, dict[str, Any]]:
    tool_calls = getattr(message, "tool_calls", None) or []
    if len(tool_calls) != 1:
        raise ValueError(f"Expected exactly 1 tool call for {expected_name}, received {len(tool_calls)}.")

    tool_call = tool_calls[0]
    fn_name = getattr(getattr(tool_call, "function", None), "name", None)
    if fn_name != expected_name or fn_name not in ALLOWED_TOOLS:
        raise ValueError(f"Unexpected or disallowed tool request: {fn_name!r}.")

    raw_args = getattr(tool_call.function, "arguments", "")
    try:
        args = json.loads(raw_args)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Malformed JSON arguments for {expected_name}: {exc}") from exc

    if not isinstance(args, dict):
        raise ValueError(f"Tool arguments for {expected_name} must be a JSON object.")

    val = args.get(required_key)
    if not isinstance(val, str) or not val.strip():
        raise ValueError(f"Missing or invalid required argument '{required_key}' for {expected_name}.")

    return tool_call, args


def _validate_final_consistency(
    result: LibraryResponse,
    find_result: dict[str, Any],
    availability_result: dict[str, Any] | None,
) -> None:
    """Verify semantic accuracy of the Pydantic-validated response against observed tool results."""
    if not find_result.get("found"):
        if result.status != "not_found":
            raise ValueError(
                f"Inconsistent status: expected 'not_found' when book is missing, got {result.status!r}."
            )
        if result.book_id is not None:
            raise ValueError(
                f"Inconsistent book_id: expected null for not_found book, got {result.book_id!r}."
            )
        return

    expected_id = find_result["book_id"]
    if availability_result is None or "error" in availability_result:
        if result.status != "error":
            raise ValueError("Expected 'error' status when availability lookup failed.")
        return

    copies = int(availability_result["available_copies"])
    expected_status = "available" if copies > 0 else "unavailable"

    if result.book_id != expected_id:
        raise ValueError(
            f"Inconsistent book_id: tool returned {expected_id!r}, final response has {result.book_id!r}."
        )
    if result.status != expected_status:
        raise ValueError(
            f"Inconsistent status: expected {expected_status!r} for {copies} copies, got {result.status!r}."
        )

    # Check if the message mentions an explicit numeric copy count that contradicts the tool result.
    copy_mentions = re.findall(r"\b(\d+)\s+cop(?:y|ies)\b", result.message, flags=re.IGNORECASE)
    for mentioned in copy_mentions:
        if int(mentioned) != copies:
            raise ValueError(
                f"Inconsistent copy count in message: mentioned {mentioned}, tool returned {copies}."
            )


def run_library_assistant(
    question: str,
    client: OpenAI | None = None,
    model: str | None = None,
    books_path: str | Path | None = None,
    execution_log: list[dict[str, Any]] | None = None,
) -> LibraryResponse:
    """Execute the fixed two-stage library assistant workflow and return a validated LibraryResponse."""
    log = execution_log if execution_log is not None else []
    cleaned_question = question.strip()
    if not cleaned_question:
        return _build_error_response("Unknown", "Please enter a non-empty book question.")

    if client is None:
        load_dotenv()
        api_key = os.getenv("NVIDIA_API_KEY")
        if not api_key or api_key == "PASTE_YOUR_NVIDIA_KEY_HERE":
            return _build_error_response(
                "Unknown",
                "NVIDIA_API_KEY is missing. Set it in your local .env file before running live queries.",
            )
        base_url = os.getenv("BASE_URL", "https://integrate.api.nvidia.com/v1")
        model = model or os.getenv("MODEL", "openai/gpt-oss-20b")
        client = OpenAI(base_url=base_url, api_key=api_key, timeout=60.0, max_retries=0)
    else:
        model = model or os.getenv("MODEL", "openai/gpt-oss-20b")

    messages: list[dict[str, Any]] = [
        {
            "role": "system",
            "content": (
                "You are a library assistant. Use the provided tools to look up books and check "
                "their availability. Never invent book IDs, availability, or copy counts."
            ),
        },
        {"role": "user", "content": cleaned_question},
    ]

    rounds_executed = 0
    inferred_title = "Unknown"

    # Stage A: Find the book
    try:
        stage_a_resp = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=[find_book_tool],
            tool_choice={"type": "function", "function": {"name": "find_book"}},
            max_tokens=2048,
            stream=False,
        )
        stage_a_msg = stage_a_resp.choices[0].message
        tool_call_a, args_a = _parse_single_tool_call(stage_a_msg, "find_book", "title")
        inferred_title = args_a["title"].strip()
    except Exception as exc:
        log.append({"stage": "A", "outcome": "error", "detail": str(exc)})
        return _build_error_response(inferred_title, f"Controlled error in book lookup stage: {exc}")

    messages.append(_assistant_tool_call_message(stage_a_msg))

    try:
        find_result = ALLOWED_TOOLS["find_book"](title=args_a["title"], books_path=books_path)
    except (FileNotFoundError, json.JSONDecodeError, ValueError, OSError) as exc:
        log.append({"stage": "A", "tool": "find_book", "outcome": "file_error", "detail": str(exc)})
        return _build_error_response(
            inferred_title,
            f"Unable to read library catalog safely: {exc}",
        )

    rounds_executed += 1
    inferred_title = find_result.get("title") or inferred_title
    log.append({"stage": "A", "tool": "find_book", "args": {"title": args_a["title"]}, "result": find_result})
    messages.append(
        {
            "role": "tool",
            "tool_call_id": tool_call_a.id,
            "content": json.dumps(find_result),
        }
    )

    availability_result: dict[str, Any] | None = None

    # Stage B: Check availability only if the book was found and within tool round budget
    if find_result.get("found") and rounds_executed < MAX_TOOL_ROUNDS:
        expected_book_id = find_result["book_id"]
        try:
            stage_b_resp = client.chat.completions.create(
                model=model,
                messages=messages,
                tools=[check_availability_tool],
                tool_choice={"type": "function", "function": {"name": "check_availability"}},
                max_tokens=2048,
                stream=False,
            )
            stage_b_msg = stage_b_resp.choices[0].message
            tool_call_b, args_b = _parse_single_tool_call(
                stage_b_msg, "check_availability", "book_id"
            )
            if args_b["book_id"].strip().casefold() != str(expected_book_id).casefold():
                raise ValueError(
                    f"Proposed book_id {args_b['book_id']!r} does not match found book_id {expected_book_id!r}."
                )
        except Exception as exc:
            log.append({"stage": "B", "outcome": "rejected", "detail": str(exc)})
            return _build_error_response(
                inferred_title,
                f"Controlled error in availability stage: {exc}",
                book_id=expected_book_id,
            )

        messages.append(_assistant_tool_call_message(stage_b_msg))

        try:
            availability_result = ALLOWED_TOOLS["check_availability"](
                book_id=expected_book_id, books_path=books_path
            )
        except (FileNotFoundError, json.JSONDecodeError, ValueError, OSError) as exc:
            log.append(
                {"stage": "B", "tool": "check_availability", "outcome": "file_error", "detail": str(exc)}
            )
            return _build_error_response(
                inferred_title,
                f"Unable to read library catalog safely: {exc}",
                book_id=expected_book_id,
            )

        if "error" in availability_result:
            log.append(
                {
                    "stage": "B",
                    "tool": "check_availability",
                    "args": {"book_id": expected_book_id},
                    "result": availability_result,
                }
            )
            return _build_error_response(
                inferred_title,
                f"Availability lookup failed: {availability_result['error']}.",
                book_id=expected_book_id,
            )

        rounds_executed += 1
        log.append(
            {
                "stage": "B",
                "tool": "check_availability",
                "args": {"book_id": expected_book_id},
                "result": availability_result,
            }
        )
        messages.append(
            {
                "role": "tool",
                "tool_call_id": tool_call_b.id,
                "content": json.dumps(availability_result),
            }
        )

    # Final structured request with no tools offered
    messages.append(
        {
            "role": "system",
            "content": (
                "Produce the final LibraryResponse JSON based ONLY on the observed tool results. "
                "Use 'available' when available_copies > 0, 'unavailable' when available_copies == 0, "
                "and 'not_found' with book_id: null when found is false."
            ),
        }
    )

    try:
        final_response = client.beta.chat.completions.parse(
            model=model,
            messages=messages,
            response_format=LibraryResponse,
            max_tokens=2048,
        )
        final_msg = final_response.choices[0].message
        if getattr(final_msg, "refusal", None):
            raise ValueError("The model declined to provide a final answer.")
        result = getattr(final_msg, "parsed", None)
        if result is None:
            raise ValueError("The model returned no parsed final answer.")
        if not isinstance(result, LibraryResponse):
            result = LibraryResponse.model_validate(result)
        _validate_final_consistency(result, find_result, availability_result)
        log.append({"stage": "final", "outcome": "ok", "status": result.status})
        return result
    except Exception as exc:
        log.append({"stage": "final", "outcome": "error", "detail": str(exc)})
        fallback_id = find_result.get("book_id") if find_result.get("found") else None
        return _build_error_response(
            inferred_title,
            f"Controlled validation/API error during final response: {exc}",
            book_id=fallback_id,
        )


def main() -> None:
    question = input("Ask the library assistant about a book: ").strip()
    log: list[dict[str, Any]] = []
    result = run_library_assistant(question, execution_log=log)
    print("\n--- Execution Log ---")
    print(json.dumps(log, indent=2))
    print("\n--- Final Structured Answer ---")
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
