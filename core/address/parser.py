"""Address parsing and binary formatting utilities."""


def parse_logical_address(raw_input: str) -> int:
    """Parse a user-supplied logical address in decimal or hexadecimal (0x...)."""
    text = raw_input.strip()
    if not text:
        raise ValueError("Logical address cannot be empty.")
    if text.startswith("-"):
        raise ValueError("Logical address must be a non-negative integer.")
    try:
        if text.lower().startswith("0x"):
            value = int(text, 16)
        else:
            value = int(text, 10)
    except ValueError as exc:
        raise ValueError(
            f"Invalid address '{raw_input}'. Enter a decimal integer (e.g. 540) or hex (e.g. 0x021C)."
        ) from exc
    if value < 0:
        raise ValueError("Logical address must be non-negative.")
    return value


def format_binary(value: int, width: int) -> str:
    """Format an integer as a zero-padded binary string grouped every 4 bits."""
    raw = format(value, f"0{max(width, 1)}b")
    groups = []
    while raw:
        groups.append(raw[-4:])
        raw = raw[:-4]
    return " ".join(reversed(groups))
