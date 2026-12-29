# usage-brake

> Saves your Claude Code usage limit: caps subagents per prompt and blocks reading huge or generated files in full.

A small [Claude Code](https://code.claude.com) plugin. Requires `python3` on your PATH.

## Install
```
/plugin marketplace add LeonTab-3/usage-brake
/plugin install usage-brake@usage-brake
```

## The problem
Usage limits disappear fast when an agent spawns many subagents or pulls a whole lock file into context.

## What it does
- Allows 3 subagents per prompt, then blocks further ones (`USAGE_BRAKE_AGENTS`).
- Blocks reading lock files, minified files, source maps and files over 200 KB in full (`USAGE_BRAKE_KB`). Reading a part with `offset`/`limit` still works.

No network access.

## Limits
It does not measure your plan usage and promises no fixed saving. It only stops two common expensive habits.

## Development
```
python3 -m unittest discover -s tests
claude plugin validate .
```
Issues and pull requests are welcome.

## License
MIT
