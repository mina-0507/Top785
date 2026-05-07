from .base import BankProduct

class Credit(BankProduct):
    """Класс для расчёта кредита"""
    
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
    
    def _annuity_coefficient(self):
        if self._monthly_rate == 0:
            return 1 / self._term
        return (self._monthly_rate * (1 + self._monthly_rate) ** self._term) / ((1 + self._monthly_rate) ** self._term - 1)
    
    def calculate(self):
        k = self._annuity_coefficient()
        self._monthly_payment = round(self._amount * k, 2)
        self._total_payment = round(self._monthly_payment * self._term, 2)
        self._overpayment = round(self._total_payment - self._amount, 2)
        self._result = {
            'monthly_payment': self._monthly_payment,
            'total_payment': self._total_payment,
            'overpayment': self._overpayment
        }
        return self._result
    
    def get_schedule(self):
        if self._result is None:
            self.calculate()
        
        schedule = []
        remaining = self._amount
        
        for month in range(1, self._term + 1):
            interest = round(remaining * self._monthly_rate, 2)
            principal = round(self._monthly_payment - interest, 2)
            remaining = round(remaining - principal, 2)
            
            schedule.append({
                'month': month,
                'payment': self._monthly_payment,
                'principal': principal,
                'interest': interest,
                'remaining': max(remaining, 0)
            })
        
        return schedule
    
    def __str__(self):
        if self._result:
            return f"Кредит: {self._amount} руб, {self._rate}%, {self._term} мес -> платёж {self._monthly_payment} руб"
        return f"Кредит: {self._amount} руб, {self._rate}%, {self._term} мес"
    
    def __add__(self, other):
        if isinstance(other, Credit):
            return Credit(self._amount + other._amount, 
                         (self._rate + other._rate) / 2,
                         max(self._term, other._term))
        return NotImplemented
    
    def __len__(self):
        return self._term