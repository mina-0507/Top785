from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window
from bank_package import Credit, Installment, Deposit
from openpyxl import Workbook
from docx import Document
from datetime import datetime

Window.clearcolor = (0, 0, 0, 1)
Window.size = (800, 850)

RED = (1, 0.2, 0.2, 1)
GREEN = (0.2, 1, 0.2, 1)
BLUE = (0.2, 0.5, 1, 1)

class CreditTab(BoxLayout):
    def __init__(self, parent_app, **kwargs):
        super().__init__(**kwargs)
        self.parent_app = parent_app
        self.orientation = 'vertical'
        self.padding = 20
        self.spacing = 20

        lbl = Label(text='ВВЕДИТЕ ДАННЫЕ', size_hint_y=None, height=55, bold=True, color=(1,1,1,1), font_size=24)
        self.add_widget(lbl)

        self.amount = self.add_input_row('Сумма кредита (руб):', '100000')
        self.rate = self.add_input_row('Годовая ставка (%):', '15')
        self.months = self.add_input_row('Срок (месяцев):', '12')

        btn = Button(text='РАССЧИТАТЬ', size_hint_y=None, height=70, background_color=RED, color=(1,1,1,1), font_size=22, bold=True)
        btn.bind(on_press=self.calc)
        self.add_widget(btn)

        self.add_widget(Label(text='РЕЗУЛЬТАТ', size_hint_y=None, height=55, bold=True, color=(1,1,1,1), font_size=24))

        self.scroll = ScrollView()
        self.result_label = Label(text='', size_hint_y=None, valign='top', halign='left', color=(1,1,1,1), font_size=18)
        self.result_label.bind(size=self.result_label.setter('text_size'))
        self.scroll.add_widget(self.result_label)
        self.add_widget(self.scroll)

        row = BoxLayout(size_hint_y=None, height=70, spacing=15)
        btn_excel = Button(text='СОХРАНИТЬ В EXCEL', background_color=GREEN, color=(0,0,0,1), font_size=20, bold=True)
        btn_excel.bind(on_press=self.save_excel)
        btn_word = Button(text='СОХРАНИТЬ В WORD', background_color=BLUE, color=(0,0,0,1), font_size=20, bold=True)
        btn_word.bind(on_press=self.save_word)
        row.add_widget(btn_excel)
        row.add_widget(btn_word)
        self.add_widget(row)

        self.data = None

    def add_input_row(self, label_text, default_value):
        row = BoxLayout(size_hint_y=None, height=65, spacing=15)
        lbl = Label(text=label_text, size_hint_x=0.5, halign='right', color=(1,1,1,1), font_size=20)
        inp = TextInput(text=default_value, multiline=False, size_hint_x=0.5, font_size=20,
                        background_color=(0.2, 0.2, 0.2, 1), foreground_color=(1,1,1,1))
        row.add_widget(lbl)
        row.add_widget(inp)
        self.add_widget(row)
        return inp

    def calc(self, instance):
        try:
            a = float(self.amount.text)
            r = float(self.rate.text)
            m = int(self.months.text)
            cr = Credit(a, r, m)
            res = cr.calculate()
            sched = cr.get_schedule()
            self.data = {
                'type':'Кредит', 'sum':a, 'rate':r, 'months':m,
                'payment':res['monthly_payment'], 'total':res['total_payment'],
                'over':res['overpayment'], 'schedule':sched,
                'date':datetime.now().strftime("%d.%m.%Y %H:%M")
            }
            self.parent_app.add_to_history(self.data)
            text = f"\nСумма кредита: {a:,.0f} руб\n"
            text += f"Ставка: {r}%\n"
            text += f"Срок: {m} мес\n"
            text += f"Ежемесячный платёж: {res['monthly_payment']:,.2f} руб\n"
            text += f"Общая сумма: {res['total_payment']:,.2f} руб\n"
            text += f"Переплата: {res['overpayment']:,.2f} руб\n\n"
            text += "ГРАФИК ПЛАТЕЖЕЙ:\n"
            for p in sched:
                text += f"Месяц {p['month']}: {p['payment']:,.2f} руб | проценты {p['interest']:,.2f} | остаток {p['remaining']:,.2f}\n"
            self.result_label.text = text
            self.result_label.size_hint_y = None
            self.result_label.height = max(500, len(sched) * 38)
        except Exception as e:
            self.result_label.text = f'Ошибка: {e}'

    def save_excel(self, instance):
        if not self.data: return
        wb = Workbook()
        ws = wb.active
        ws['A1'] = "КРЕДИТ"
        ws['A2'] = f"Сумма: {self.data['sum']} руб"
        ws['A3'] = f"Ставка: {self.data['rate']}%"
        ws['A4'] = f"Срок: {self.data['months']} мес"
        ws['A5'] = f"Платёж: {self.data['payment']} руб"
        ws['A6'] = f"Всего: {self.data['total']} руб"
        ws['A7'] = f"Переплата: {self.data['over']} руб"
        ws['A9'] = "Месяц"
        ws['B9'] = "Платёж"
        ws['C9'] = "Проценты"
        ws['D9'] = "Остаток"
        for i, p in enumerate(self.data['schedule'], 10):
            ws[f'A{i}'] = p['month']
            ws[f'B{i}'] = p['payment']
            ws[f'C{i}'] = p['interest']
            ws[f'D{i}'] = p['remaining']
        wb.save(f'credit_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx')
        self.result_label.text += "\n\nСохранено в Excel"

    def save_word(self, instance):
        if not self.data: return
        doc = Document()
        doc.add_heading('Кредит', 0)
        doc.add_paragraph(f'Сумма: {self.data["sum"]:,.2f} руб')
        doc.add_paragraph(f'Ставка: {self.data["rate"]}%')
        doc.add_paragraph(f'Срок: {self.data["months"]} мес')
        doc.add_paragraph(f'Платёж: {self.data["payment"]:,.2f} руб')
        doc.add_paragraph(f'Всего: {self.data["total"]:,.2f} руб')
        doc.add_paragraph(f'Переплата: {self.data["over"]:,.2f} руб')
        doc.add_heading('График платежей', level=1)
        table = doc.add_table(rows=1, cols=4)
        table.style = 'Table Grid'
        for i, h in enumerate(['Месяц', 'Платёж', 'Проценты', 'Остаток']):
            table.rows[0].cells[i].text = h
        for p in self.data['schedule']:
            row = table.add_row()
            row.cells[0].text = str(p['month'])
            row.cells[1].text = f"{p['payment']:.2f}"
            row.cells[2].text = f"{p['interest']:.2f}"
            row.cells[3].text = f"{p['remaining']:.2f}"
        doc.save(f'credit_{datetime.now().strftime("%Y%m%d_%H%M%S")}.docx')
        self.result_label.text += "\n\nСохранено в Word"

class InstallmentTab(BoxLayout):
    def __init__(self, parent_app, **kwargs):
        super().__init__(**kwargs)
        self.parent_app = parent_app
        self.orientation = 'vertical'
        self.padding = 20
        self.spacing = 20

        lbl = Label(text='ВВЕДИТЕ ДАННЫЕ', size_hint_y=None, height=55, bold=True, color=(1,1,1,1), font_size=24)
        self.add_widget(lbl)

        self.amount = self.add_input_row('Сумма покупки (руб):', '50000')
        self.months = self.add_input_row('Срок (месяцев):', '6')

        btn = Button(text='РАССЧИТАТЬ', size_hint_y=None, height=70, background_color=RED, color=(1,1,1,1), font_size=22, bold=True)
        btn.bind(on_press=self.calc)
        self.add_widget(btn)

        self.add_widget(Label(text='РЕЗУЛЬТАТ', size_hint_y=None, height=55, bold=True, color=(1,1,1,1), font_size=24))

        self.scroll = ScrollView()
        self.result_label = Label(text='', size_hint_y=None, valign='top', halign='left', color=(1,1,1,1), font_size=18)
        self.result_label.bind(size=self.result_label.setter('text_size'))
        self.scroll.add_widget(self.result_label)
        self.add_widget(self.scroll)

        row = BoxLayout(size_hint_y=None, height=70, spacing=15)
        btn_excel = Button(text='СОХРАНИТЬ В EXCEL', background_color=GREEN, color=(0,0,0,1), font_size=20, bold=True)
        btn_excel.bind(on_press=self.save_excel)
        btn_word = Button(text='СОХРАНИТЬ В WORD', background_color=BLUE, color=(0,0,0,1), font_size=20, bold=True)
        btn_word.bind(on_press=self.save_word)
        row.add_widget(btn_excel)
        row.add_widget(btn_word)
        self.add_widget(row)

        self.data = None

    def add_input_row(self, label_text, default_value):
        row = BoxLayout(size_hint_y=None, height=65, spacing=15)
        lbl = Label(text=label_text, size_hint_x=0.5, halign='right', color=(1,1,1,1), font_size=20)
        inp = TextInput(text=default_value, multiline=False, size_hint_x=0.5, font_size=20,
                        background_color=(0.2, 0.2, 0.2, 1), foreground_color=(1,1,1,1))
        row.add_widget(lbl)
        row.add_widget(inp)
        self.add_widget(row)
        return inp

    def calc(self, instance):
        try:
            a = float(self.amount.text)
            m = int(self.months.text)
            inst = Installment(a, m)
            res = inst.calculate()
            self.data = {
                'type':'Рассрочка', 'sum':a, 'months':m,
                'payment':res['monthly_payment'],
                'date':datetime.now().strftime("%d.%m.%Y %H:%M")
            }
            self.parent_app.add_to_history(self.data)
            text = f"\nСумма покупки: {a:,.2f} руб\n"
            text += f"Срок: {m} мес\n"
            text += f"Ежемесячный платёж: {res['monthly_payment']:,.2f} руб\n"
            text += f"Общая сумма: {a:,.2f} руб\n"
            text += f"Переплата: 0 руб\n"
            self.result_label.text = text
        except Exception as e:
            self.result_label.text = f'Ошибка: {e}'

    def save_excel(self, instance):
        if not self.data: return
        wb = Workbook()
        ws = wb.active
        ws['A1'] = "РАССРОЧКА"
        ws['A2'] = f"Сумма: {self.data['sum']} руб"
        ws['A3'] = f"Срок: {self.data['months']} мес"
        ws['A4'] = f"Платёж: {self.data['payment']} руб"
        wb.save(f'installment_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx')
        self.result_label.text += "\n\nСохранено в Excel"

    def save_word(self, instance):
        if not self.data: return
        doc = Document()
        doc.add_heading('Рассрочка', 0)
        doc.add_paragraph(f'Сумма: {self.data["sum"]:,.2f} руб')
        doc.add_paragraph(f'Срок: {self.data["months"]} мес')
        doc.add_paragraph(f'Платёж: {self.data["payment"]:,.2f} руб')
        doc.save(f'installment_{datetime.now().strftime("%Y%m%d_%H%M%S")}.docx')
        self.result_label.text += "\n\nСохранено в Word"

class DepositTab(BoxLayout):
    def __init__(self, parent_app, **kwargs):
        super().__init__(**kwargs)
        self.parent_app = parent_app
        self.orientation = 'vertical'
        self.padding = 20
        self.spacing = 20

        lbl = Label(text='ВВЕДИТЕ ДАННЫЕ', size_hint_y=None, height=55, bold=True, color=(1,1,1,1), font_size=24)
        self.add_widget(lbl)

        self.amount = self.add_input_row('Сумма вклада (руб):', '100000')
        self.rate = self.add_input_row('Годовая ставка (%):', '12')
        self.months = self.add_input_row('Срок (месяцев):', '12')

        btn = Button(text='РАССЧИТАТЬ', size_hint_y=None, height=70, background_color=RED, color=(1,1,1,1), font_size=22, bold=True)
        btn.bind(on_press=self.calc)
        self.add_widget(btn)

        self.add_widget(Label(text='РЕЗУЛЬТАТ', size_hint_y=None, height=55, bold=True, color=(1,1,1,1), font_size=24))

        self.scroll = ScrollView()
        self.result_label = Label(text='', size_hint_y=None, valign='top', halign='left', color=(1,1,1,1), font_size=18)
        self.result_label.bind(size=self.result_label.setter('text_size'))
        self.scroll.add_widget(self.result_label)
        self.add_widget(self.scroll)

        row = BoxLayout(size_hint_y=None, height=70, spacing=15)
        btn_excel = Button(text='СОХРАНИТЬ В EXCEL', background_color=GREEN, color=(0,0,0,1), font_size=20, bold=True)
        btn_excel.bind(on_press=self.save_excel)
        btn_word = Button(text='СОХРАНИТЬ В WORD', background_color=BLUE, color=(0,0,0,1), font_size=20, bold=True)
        btn_word.bind(on_press=self.save_word)
        row.add_widget(btn_excel)
        row.add_widget(btn_word)
        self.add_widget(row)

        self.data = None

    def add_input_row(self, label_text, default_value):
        row = BoxLayout(size_hint_y=None, height=65, spacing=15)
        lbl = Label(text=label_text, size_hint_x=0.5, halign='right', color=(1,1,1,1), font_size=20)
        inp = TextInput(text=default_value, multiline=False, size_hint_x=0.5, font_size=20,
                        background_color=(0.2, 0.2, 0.2, 1), foreground_color=(1,1,1,1))
        row.add_widget(lbl)
        row.add_widget(inp)
        self.add_widget(row)
        return inp

    def calc(self, instance):
        try:
            a = float(self.amount.text)
            r = float(self.rate.text)
            m = int(self.months.text)
            dep = Deposit(a, r, m)
            res = dep.calculate()
            self.data = {
                'type':'Вклад', 'sum':a, 'rate':r, 'months':m,
                'final':res['final_amount'], 'interest':res['total_interest'],
                'date':datetime.now().strftime("%d.%m.%Y %H:%M")
            }
            self.parent_app.add_to_history(self.data)
            text = f"\nСумма вклада: {a:,.2f} руб\n"
            text += f"Ставка: {r}%\n"
            text += f"Срок: {m} мес\n"
            text += f"Итоговая сумма: {res['final_amount']:,.2f} руб\n"
            text += f"Начислено процентов: {res['total_interest']:,.2f} руб\n"
            self.result_label.text = text
        except Exception as e:
            self.result_label.text = f'Ошибка: {e}'

    def save_excel(self, instance):
        if not self.data: return
        wb = Workbook()
        ws = wb.active
        ws['A1'] = "ВКЛАД"
        ws['A2'] = f"Сумма: {self.data['sum']} руб"
        ws['A3'] = f"Ставка: {self.data['rate']}%"
        ws['A4'] = f"Срок: {self.data['months']} мес"
        ws['A5'] = f"Итого: {self.data['final']} руб"
        ws['A6'] = f"Проценты: {self.data['interest']} руб"
        wb.save(f'deposit_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx')
        self.result_label.text += "\n\nСохранено в Excel"

    def save_word(self, instance):
        if not self.data: return
        doc = Document()
        doc.add_heading('Вклад', 0)
        doc.add_paragraph(f'Сумма: {self.data["sum"]:,.2f} руб')
        doc.add_paragraph(f'Ставка: {self.data["rate"]}%')
        doc.add_paragraph(f'Срок: {self.data["months"]} мес')
        doc.add_paragraph(f'Итого: {self.data["final"]:,.2f} руб')
        doc.add_paragraph(f'Проценты: {self.data["interest"]:,.2f} руб')
        doc.save(f'deposit_{datetime.now().strftime("%Y%m%d_%H%M%S")}.docx')
        self.result_label.text += "\n\nСохранено в Word"

class HistoryTab(BoxLayout):
    def __init__(self, parent_app, **kwargs):
        super().__init__(**kwargs)
        self.parent_app = parent_app
        self.orientation = 'vertical'
        self.padding = 20
        self.spacing = 20

        lbl = Label(text='ИСТОРИЯ РАСЧЁТОВ', size_hint_y=None, height=60, bold=True, color=(1,1,1,1), font_size=26)
        self.add_widget(lbl)

        btn = Button(text='ОБНОВИТЬ', size_hint_y=None, height=60, background_color=BLUE, color=(0,0,0,1), font_size=22, bold=True)
        btn.bind(on_press=self.refresh)
        self.add_widget(btn)

        self.scroll = ScrollView()
        self.history_label = Label(text='', size_hint_y=None, valign='top', halign='left', color=(1,1,1,1), font_size=18)
        self.history_label.bind(size=self.history_label.setter('text_size'))
        self.scroll.add_widget(self.history_label)
        self.add_widget(self.scroll)
        self.refresh(None)

    def refresh(self, instance):
        text = ''
        for item in self.parent_app.history:
            text += '=' * 70 + '\n'
            text += f'{item["type"]}  |  {item["date"]}\n'
            text += '-' * 70 + '\n'
            if item['type'] == 'Кредит':
                text += f'Сумма: {item["sum"]:,.0f} руб | Ставка: {item["rate"]}% | Срок: {item["months"]} мес\n'
                text += f'Платёж: {item["payment"]:,.2f} руб | Всего: {item["total"]:,.2f} руб | Переплата: {item["over"]:,.2f} руб\n'
            elif item['type'] == 'Рассрочка':
                text += f'Сумма: {item["sum"]:,.2f} руб | Срок: {item["months"]} мес | Платёж: {item["payment"]:,.2f} руб\n'
            elif item['type'] == 'Вклад':
                text += f'Сумма: {item["sum"]:,.2f} руб | Ставка: {item["rate"]}% | Срок: {item["months"]} мес\n'
                text += f'Итоговая сумма: {item["final"]:,.2f} руб | Проценты: {item["interest"]:,.2f} руб\n'
            text += '\n'
        if not self.parent_app.history:
            text = 'Нет сохранённых расчётов'
        self.history_label.text = text
        self.history_label.size_hint_y = None
        self.history_label.height = max(300, len(self.parent_app.history) * 180)

class BankApp(App):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.history = []

    def add_to_history(self, data):
        self.history.insert(0, data)
        if len(self.history) > 20:
            self.history.pop()

    def build(self):
        self.title = "Банковские услуги"
        root = BoxLayout(orientation='vertical')
        tabs = TabbedPanel(size_hint_y=0.95)
        tabs.do_default_tab = False
        tabs.add_widget(TabbedPanelItem(text='Кредит', content=CreditTab(self)))
        tabs.add_widget(TabbedPanelItem(text='Рассрочка', content=InstallmentTab(self)))
        tabs.add_widget(TabbedPanelItem(text='Вклад', content=DepositTab(self)))
        tabs.add_widget(TabbedPanelItem(text='История', content=HistoryTab(self)))
        root.add_widget(tabs)
        return root

if __name__ == '__main__':
    BankApp().run()