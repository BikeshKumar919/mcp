"""One JSON-RPC message per line. This teaching subset supports only add."""

import json
import sys


def error(request_id: int | str | None, code: int, message: str) -> dict:
    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "error": {"code": code, "message": message},
    }


def add(a: int, b: int) -> int:
    return a + b


def reject_constant(value: str) -> None:
    # Python's decoder otherwise accepts NaN and Infinity outside standard JSON.
    raise ValueError(value)


def handle(line: str) -> dict | None:
    try:
        request = json.loads(line, parse_constant=reject_constant)
    except ValueError:
        return error(None, -32700, "Parse error")

    if not isinstance(request, dict):
        return error(None, -32600, "Invalid Request")

    request_id = request.get("id")
    method = request.get("method")
    params = request.get("params", {})
    if (
        request.get("jsonrpc") != "2.0"
        or not isinstance(method, str)
        or (request_id is not None and type(request_id) not in (int, str))
        or not isinstance(params, (dict, list))
    ):
        return error(None, -32600, "Invalid Request")

    if method != "add":
        response = error(request_id, -32601, "Method not found")
    elif (
        not isinstance(params, dict)
        or set(params) != {"a", "b"}
        or any(type(value) is not int for value in params.values())
    ):
        response = error(request_id, -32602, "Invalid params")
    else:
        result = add(**params)
        response = {"jsonrpc": "2.0", "id": request_id, "result": result}

    # Execute notifications too, but suppress both success and error replies.
    return response if "id" in request else None


def main() -> None:
    for line in sys.stdin:
        response = handle(line)
        if response is not None:
            print(json.dumps(response, ensure_ascii=True), flush=True)


if __name__ == "__main__":
    main()
