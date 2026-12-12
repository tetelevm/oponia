from typing import Any

from ._base import _PrimitiveFilter


class _NumericFilter(_PrimitiveFilter):
    def prepare_value(self, value: Any) -> int:
        return int(value)


class Equal(_NumericFilter):
    def execute(self, value: int) -> bool:
        return self.value == value


class Not(_NumericFilter):
    def execute(self, value: int) -> bool:
        return self.value != value


class NotNonum(_PrimitiveFilter):
    def execute(self, value: Any) -> bool:
        return self.value != value


class Is(_PrimitiveFilter):
    def execute(self, value: Any) -> bool:
        return self.value == value


class OneOf(_PrimitiveFilter):
    def execute(self, *options: Any) -> bool:
        return self.value in options


class More(_NumericFilter):
    def execute(self, value: int) -> bool:
        return self.value > value


class Less(_NumericFilter):
    def execute(self, value: int) -> bool:
        return self.value < value


class MoreEqual(_NumericFilter):
    def execute(self, value: int) -> bool:
        return self.value >= value


class LessEqual(_NumericFilter):
    def execute(self, value: int) -> bool:
        return self.value <= value


class Between(_NumericFilter):
    def execute(self, minimum: int, maximum: int) -> bool:
        return minimum <= self.value <= maximum
