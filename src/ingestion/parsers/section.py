from dataclasses import dataclass, field


@dataclass(frozen=True)
class Section:
    location: str
    text: str
    provenance: dict = field(default_factory=dict)
    context: str = ""
