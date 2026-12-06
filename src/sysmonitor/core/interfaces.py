from typing import Protocol, TypeVar

T_co = TypeVar("T_co", covariant=True)


class Collector(Protocol[T_co]):
    def collect(self) -> T_co: ...
