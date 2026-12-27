"""Names in the scene. The planner prompt lists the same two names."""
import re



def find(name: str | None) -> str:
    key = re.sub(r"[\s\-]+", "_", (name or "").strip().lower())
    key = key.removeprefix("the_")
    if key not in ("red_block", "goal"):
        raise ValueError(f"Not in the scene: {name!r}")
    return key
