import hashlib, json, os, sys, tempfile

MAX_AGENTS = int(os.environ.get("USAGE_BRAKE_AGENTS", "3"))
MAX_KB = int(os.environ.get("USAGE_BRAKE_KB", "200"))
GENERATED = ("package-lock.json", "yarn.lock", "pnpm-lock.yaml", "cargo.lock", "poetry.lock", "composer.lock", "uv.lock")
GENERATED_SUFFIX = (".min.js", ".min.css", ".map")
MEDIA = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".ipynb")


def deny(reason):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
          "permissionDecision": "deny", "permissionDecisionReason": "usage-brake: " + reason}}))


def main():
    data = json.load(sys.stdin)
    base = os.environ.get("CLAUDE_PLUGIN_DATA") or os.path.join(tempfile.gettempdir(), "usage-brake")
    os.makedirs(base, exist_ok=True)
    counter = os.path.join(base, hashlib.sha256(data.get("session_id", "default").encode()).hexdigest()[:16])

    if data.get("hook_event_name") == "UserPromptSubmit":
        if os.path.exists(counter):
            os.remove(counter)
        return

    args = data.get("tool_input") or {}
    if data.get("tool_name") in ("Agent", "Task"):
        with open(counter, "a") as f:
            f.write(".")
        if os.path.getsize(counter) > MAX_AGENTS:
            deny(f"limit of {MAX_AGENTS} subagents for this prompt reached. Do the rest yourself "
                 "or ask the user whether more are worth the usage.")
        return

    path = args.get("file_path", "")
    name = os.path.basename(path).lower()
    if args.get("limit") or args.get("offset") or name.endswith(MEDIA) or not os.path.isfile(path):
        return
    size = os.path.getsize(path) // 1024
    if name in GENERATED or name.endswith(GENERATED_SUFFIX) or size > MAX_KB:
        deny(f"{name} is large or generated ({size} KB). Search it with Grep, or read only the "
             "part you need using offset and limit.")


main()
