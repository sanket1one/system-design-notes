import random
import string
from abc import ABC, abstractmethod

class ShortCodeStrategy(ABC):
    @abstractmethod
    def generate(self, long_url: str) -> str:
        pass

class RandomAlphanumericStrategy(ShortCodeStrategy):
    def __init__(self, length: int = 6):
        self.length = length
        self.characters = string.ascii_letters + string.digits

    def generate(self, long_url: str) -> str:
        return ''.join(random.choice(self.characters) for _ in range(self.length))

class Base62Strategy(ShortCodeStrategy):
    """
    In a real system, this might use an auto-incrementing ID from a DB
    and convert it to Base62. For LLD, we'll simulate it.
    """
    def __init__(self):
        self.chars = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
        self._counter = 1000000 # Starting counter

    def generate(self, long_url: str) -> str:
        self._counter += 1
        return self._encode(self._counter)

    def _encode(self, num: int) -> str:
        if num == 0:
            return self.chars[0]
        arr = []
        base = len(self.chars)
        while num:
            num, rem = divmod(num, base)
            arr.append(self.chars[rem])
        arr.reverse()
        return ''.join(arr)
