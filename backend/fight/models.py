from enum import StrEnum
from typing import Annotated, Any, Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, ValidationInfo, field_validator


class IdentifiedEntity(BaseModel):
    uuid: UUID = Field(default_factory=uuid4)


class Stats(BaseModel):
    health: int = 0
    damage: int = 0
    armor: int = 0
    special_effects: dict[str, Any] = Field(default_factory=dict)


class CombatUnitState(StrEnum):
    WAITING = "waiting"
    ATTACKING = "attacking"
    WAITING_FOR_OPPONENT = "waiting_for_opponent"
    DEAD = "dead"


class CombatUnit(Stats):
    state: CombatUnitState = CombatUnitState.WAITING
    hit_count: int = 0


class SuperAttack(BaseModel):
    required_attacks: int
    used: bool = False


class Consumable(Stats, IdentifiedEntity):
    type: Literal["potion", "scroll"]
    quantity: int = Field(default=0, ge=0)


class Character(CombatUnit, IdentifiedEntity):
    type: Literal["character"] = "character"
    super_attacks: dict[str, SuperAttack] = Field(default_factory=dict)
    normal_attacks_since_super: int = 0

    potions: list[Consumable] = Field(default_factory=list, max_length=4)
    scrolls: list[Consumable] = Field(default_factory=list, max_length=4)
    consumable_used: bool = False

    @field_validator("potions", "scrolls")
    @classmethod
    def validate_consumable_type(
        cls, items: list[Consumable], info: ValidationInfo
    ) -> list[Consumable]:
        expected_type = "potion" if info.field_name == "potions" else "scroll"
        if any(item.type != expected_type for item in items):
            raise ValueError(
                f"{info.field_name} must contain only {expected_type} items"
            )
        return items


class Monster(CombatUnit, IdentifiedEntity):
    type: Literal["monster"] = "monster"


Participant = Annotated[Character | Monster, Field(discriminator="type")]


class FightType(StrEnum):
    PVE = "pve"
    PVE_CLOSED = "pve_closed"
    PVP = "pvp"
    PVP_CLOSED = "pvp_closed"
    TOURNAMENT = "tournament"


class Fight(IdentifiedEntity):
    type: FightType
    participants: dict[str, list[Participant]] = Field(default_factory=dict)
    turn_count: int = 0
