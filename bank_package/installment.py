from .base import BankProduct

class Installment(BankProduct):
    """Класс для расчёта рассрочки (беспроцентная)"""
    
    def __init__(self, amount, term):
        super().__init__(amount, term)
        self._result = None
    
    def calculate(self):
        self._monthly_payment = round(self._amount / self._term, 2)
        self._total_payment = self._amount
        self._result = {
            'monthly_payment': self._monthly_payment,
            'total_payment': self._total_payment,
            'overpayment': 0
        }
        return self._result
    
    def get_schedule(self):
        if self._result is None:
            self.calculate()
        
        schedule = []
        remaining = self._amount
        
        for month in range(1, self._term + 1):
            remaining = round(remaining - self._monthly_payment, 2)
            schedule.append({
                'month': month,
                'payment': self._monthly_payment,
                'remaining': max(remaining, 0)
            })
        
        return schedule
    
    def __str__(self):
        return f"Рассрочка: {self._amount} руб, {self._term} мес -> платёж {round(self._amount/self._term, 2)} руб"
    
    def __mul__(self, factor):
        if isinstance(factor, (int, float)):
            return Installment(self._amount * factor, self._term)
        return NotImplemented
    
    def __bool__(self):
        return self._amount > 0