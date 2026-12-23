"""Put cochain's latest words on a market between the markers in README.md. Standard library only.

If the answer is missing or not what is expected, README.md is left as it was and the exit code is 1.
"""
import pathlib
import re
import sys
import time
import urllib.request

URL = "https://cochain.cc/v1/context/HYPE"
KEEP = ("HYPE perp on Hyperliquid, ", "bid ", "traded in ")  # the lines shown, by how each begins
README = pathlib.Path(__file__).resolve().parent.parent / "README.md"
BLOCK = re.compile(r"(<!-- cochain:start -->\n).*?(<!-- cochain:end -->)", re.S)


def fetch() -> str:
    req = urllib.request.Request(URL, headers={"User-Agent": "profile-readme/1"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                return r.read(20_000).decode("utf-8")
        except (OSError, UnicodeDecodeError) as e:
            print(f"try {attempt + 1}: {e}", file=sys.stderr)
            time.sleep(5 * attempt)
    sys.exit("no answer from cochain")


def pick(text: str) -> str:
    lines = []
    for start in KEEP:
        line = next((x.strip() for x in text.splitlines() if x.startswith(start)), None)
        if line is None:
            sys.exit(f"no line begins with {start!r}")
        if len(line) > 200 or not line.isprintable() or "`" in line or "<" in line:
            sys.exit(f"not a line to show: {line[:80]!r}")
        lines.append(line)
    return "\n".join(lines)


def main() -> None:
    old = README.read_text(encoding="utf-8")
    block = f"```text\n{pick(fetch())}\n```\n"
    new, n = BLOCK.subn(lambda m: m[1] + block + m[2], old)
    if n != 1:
        sys.exit(f"expected one marked block in README.md, found {n}")
    README.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    main()
