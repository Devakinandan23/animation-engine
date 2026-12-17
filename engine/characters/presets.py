from dataclasses import dataclass

_STYLES = (
    "skier",
    "guest",
    "fur",
    "gunner",
    "mayor",
    "owner",
    "waiter",
    "baker",
    "driver",
    "flat",
    "bowler",
    "brim",
    "scarf",
    "curl",
    "knit",
    "swept",
    "plain",
)
_EXPRESSIONS = ("neutral", "smile", "surprised", "squint", "determined", "blink", "sad")


@dataclass(frozen=True)
class CharacterSpec:
    name: str
    style: str = "plain"
    skin: str = "#fff5f0"
    body: str = "#287d99"
    clothes: str = "#fff0ca"
    hair: str = "#301c30"
    hat: str = "#246776"
    cheek: str = "#ff8d8b"
    eyes: str = "#251533"
    mouth: str = "#271425"
    ratio: float = 1.05
    band: tuple = (1.01, 1.09)
    expression: str = "smile"

    def __post_init__(self):
        if self.style not in _STYLES or self.expression not in _EXPRESSIONS:
            raise ValueError(f"{self.name}: unknown style or expression")
        if self.ratio <= 0 or not 0 < self.band[0] < self.band[1]:
            raise ValueError("Expected a positive head ratio and a low/high target band")


dew = CharacterSpec("Dew", "curl", "#fffaff", "#207a98", "#ff993f", ratio=1.08, band=(1.04, 1.12))
pip = CharacterSpec(
    "Pip", "knit", "#ffdbad", "#b94634", "#fff2cf", hat="#34898b", ratio=1.07, band=(1.03, 1.11)
)
ren = CharacterSpec(
    "Ren", "swept", "#ffd1a4", "#344d79", "#ffbd4f", hair="#301b2a", ratio=1.06, band=(1.02, 1.10)
)

skier, guest, fur, gunner, mayor, owner, waiter, baker, driver, flat, bowler, brim = [
    CharacterSpec(name, name, expression="neutral") for name in _STYLES[:12]
]
