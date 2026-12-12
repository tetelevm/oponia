from abc import ABC, abstractmethod
from typing import Any

from sqlalchemy.orm import Session

from db.models import Character


class _ComparisonFilter(ABC):
    def __init__(
        self,
        session: Session | None = None,
        character: Character | None = None,
    ) -> None:
        self.session = session
        self.character = character

    def prepare_value(self, value: Any) -> Any:
        return value

    @abstractmethod
    def execute(self, value: Any) -> bool:
        pass

    def check(self, value: Any) -> bool:
        try:
            value = self.prepare_value(value)
            return self.execute(value)
        except Exception:
            return False


class _PrimitiveFilter(_ComparisonFilter):
    def __init__(
        self,
        value: Any,
        *,
        session: Session | None = None,
        character: Character | None = None,
    ) -> None:
        super().__init__(session=session, character=character)
        self.value = value

    @abstractmethod
    def execute(self, *arguments: Any) -> bool:
        pass

    def check(self, *arguments: Any) -> bool:
        try:
            prepared = [self.prepare_value(argument) for argument in arguments]
            return self.execute(*prepared)
        except Exception:
            return False


class _DomainFilter(_ComparisonFilter):
    allowed: dict[str, type[_PrimitiveFilter]]
    default_check = "equal"

    def prepare_value(self, value: Any) -> dict:
        if isinstance(value, dict):
            return value

        if isinstance(value, list):
            if len(value) != 1:
                raise ValueError("Expected one shorthand argument")
            value = value[0]

        return {self.default_check: value}

    def prepare_argument(self, value: Any) -> Any:
        return value

    @property
    @abstractmethod
    def self_value(self) -> Any:
        pass

    def execute(self, value: dict) -> bool:
        self_value = self.self_value
        for name, arguments in value.items():
            if name not in self.allowed:
                return False

            check = self.make_check(self.allowed[name], self_value)

            if not isinstance(arguments, list):
                arguments = [arguments]

            if not self.execute_one(check, arguments):
                return False

        return True

    def make_check(
        self,
        check_type: type[_PrimitiveFilter],
        value: Any,
    ) -> _PrimitiveFilter:
        return check_type(value, session=self.session, character=self.character)

    def execute_one(self, check: _PrimitiveFilter, arguments: list[Any]) -> bool:
        prepared = [self.prepare_argument(argument) for argument in arguments]
        return check.check(*prepared)
