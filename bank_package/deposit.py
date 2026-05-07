from .base import BankProduct

class Deposit(BankProduct):
    """Класс для расчёта вклада с капитализацией"""
    
    def __init__(self, amount, rate, term):
        super().__init__(amount, term)
        self._rate = rate
        self._monthly_rate = rate / 100 / 12
        self._result = None
    
    @property
    def rate(self):
        return self._rate
    
    @rate.setter
    def rate(self, value):
        if value < 0:
            raise ValueError("Ставка не может быть отрицательной")
        self._rate = value
        self._monthly_rate = value / 100 / 12
    
    def calculate(self):
        self._final_amount = round(self._amount * (1 + self._monthly_rate) ** self._term, 2)
        self._total_interest = round(self._final_amount - self._amount, 2)
        self._result = {
            'final_amount': self._final_amount,
            'total_interest': self._total_interest
        }
        return self._result
    
    def get_schedule(self):
        if self._result is None:
            self.calculate()
        
        schedule = []
        current = self._amount
        
        for month in range(1, self._term + 1):
            interest = round(current * self._monthly_rate, 2)
            current = round(current + interest, 2)
            schedule.append({
                'month': month,
                'amount': current,
                'interest': interest
            })
        
        return schedule
    
    def __str__(self):
        if self._result:
            return f"Вклад: {self._amount} руб, {self._rate}%, {self._term} мес -> итого {self._final_amount} руб"
        return f"Вклад: {self._amount} руб, {self._rate}%, {self._term} мес"
    
    def __sub__(self, other):
        if isinstance(other, Deposit):
            return self._final_amount - other._final_amount
        return NotImplemented
    
    def __gt__(self, other):
        if isinstance(other, Deposit):
            return self._total_interest > other._total_interest
        return NotImplemented