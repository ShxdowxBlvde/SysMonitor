from typing import Protocol, TypeVar


T = TypeVar("T")

class Collector(Protocol[T]):
    def collect(self) -> T: ...

