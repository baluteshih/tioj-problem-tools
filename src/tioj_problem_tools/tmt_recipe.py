"""Read the scoring subset of a TMT batch recipe."""

from dataclasses import dataclass, field


@dataclass
class Testset:
    score: int | None = None
    text: str = ""
    count: int = 0
    includes: set[str] = field(default_factory=set)

    def names(self, index: int, width: int, name: str) -> set[str]:
        digits = len(str(self.count))
        return {
            f"{index:0{width}}-{name}-{i:0{digits}}" for i in range(1, self.count + 1)
        }


def parse_recipe(recipe: str) -> dict[str, Testset]:
    """Keep commands opaque. Each generation line produces one testcase."""
    groups: dict[str, Testset] = {}
    current = None
    for number, raw in enumerate(recipe.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        command, *args = line.split()
        try:
            if command in ("@subtask", "@testset"):
                if len(args) != (2 if command == "@subtask" else 1):
                    raise ValueError(f"invalid {command} declaration")
                name = args[0]
                if name in groups or any(c in name for c in "./\\"):
                    raise ValueError(f"duplicate or unsupported testset name {name!r}")
                score = int(args[1]) if command == "@subtask" else None
                if score is not None and score < 0:
                    raise ValueError("negative subtask score")
                groups[name] = current = Testset(score)
            elif command == "@global-validation":
                current = None
            elif command in ("@constant", "@validation", "@extra-file"):
                continue
            elif command == "@include":
                if current is None or len(args) != 1:
                    raise ValueError("invalid @include")
                if args[0] not in groups or groups[args[0]] is current:
                    raise ValueError(f"invalid include target {args[0]!r}")
                current.includes.add(args[0])
            elif current is None or (
                command.startswith("@") and command != "@description"
            ):
                raise ValueError(f"unexpected {command}")
            elif command == "@description":
                current.text = line.split(maxsplit=1)[1] if args else ""
            else:
                current.count += 1
        except ValueError as exc:
            raise ValueError(f"recipe line {number}: {exc}") from exc
    return groups
