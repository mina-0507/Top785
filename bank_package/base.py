from abc import ABC, abstractmethod
from datetime import datetime

class BankProduct(ABC):
    """Абстрактный базовый класс для всех банковских продуктов"""
    
    _counter = 0
    
    def __init__(self, amount, term):
        self._amount = amount
        self._term = term
        BankProduct._counter += 1
        self._created_at = datetime.now()
    
    @property
    def amount(self):
        return self._amount
    
    @amount.setter
    def amount(self, value):
        if value <= 0:
            raise ValueError("Сумма должна быть больше 0")
        self._amount = value
    
    @property
    def term(self):
        return self._term
    
    @term.setter
    def term(self, value):
        if value <= 0:
            raise ValueError("Срок должен быть больше 0")
        self._term = value
    
    @abstractmethod
    def calculate(self):
        pass
    
    @abstractmethod
    def get_schedule(self):
        pass
    
    def __str__(self):
        return f"{self.__class__.__name__}: сумма={self._amount}, срок={self._term}"
    
    def __repr__(self):
        return f"{self.__class__.__name__}(amount={self._amount}, term={self._term})"
    
    def __eq__(self, other):
        if isinstance(other, BankProduct):
            return self._amount == other._amount and self._term == other._term
        return False
    
    @classmethod
    def get_count(cls):
        return cls._counter