# Calculator Pro - single-file Kivy Android app
# UI language: English
import ast
import math
from datetime import date

from kivy.app import App
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.utils import get_color_from_hex

BG = get_color_from_hex("#101820")
PANEL = get_color_from_hex("#1B2836")
BTN = get_color_from_hex("#263849")
ACCENT = get_color_from_hex("#00C896")
TEXT = get_color_from_hex("#F4F7FA")
MUTED = get_color_from_hex("#AAB7C4")
DANGER = get_color_from_hex("#D95D5D")

def safe_calculate(expression):
    """Evaluate only basic arithmetic; never execute arbitrary Python."""
    expression = expression.replace("×", "*").replace("÷", "/").replace("^", "**")
    expression = expression.replace("%", "/100")
    tree = ast.parse(expression, mode="eval")

    def walk(node):
        if isinstance(node, ast.Expression):
            return walk(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = walk(node.operand)
            return value if isinstance(node.op, ast.UAdd) else -value
        if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.Mod)):
            left, right = walk(node.left), walk(node.right)
            if isinstance(node.op, ast.Add): result = left + right
            elif isinstance(node.op, ast.Sub): result = left - right
            elif isinstance(node.op, ast.Mult): result = left * right
            elif isinstance(node.op, ast.Div): result = left / right
            elif isinstance(node.op, ast.Mod): result = left % right
            else:
                if abs(right) > 100 or abs(left) > 1e12:
                    raise ValueError("Number too large")
                result = left ** right
            if not math.isfinite(result) or abs(result) > 1e100:
                raise ValueError("Result out of range")
            return result
        raise ValueError("Invalid expression")

    return walk(tree)

class CalculatorPro(App):
    def build(self):
        self.title = "Calculator Pro"
        Window.clearcolor = BG
        self.history = []
        self.root_box = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))
        self.header = Label(text="[b]🧮 Calculator Pro[/b]", markup=True, color=TEXT,
                            font_size="24sp", size_hint_y=None, height=dp(44))
        self.root_box.add_widget(self.header)
        self.mode = Spinner(text="Calculator", values=("Calculator", "BMI Calculator", "Age Calculator"),
                            size_hint_y=None, height=dp(46), background_color=ACCENT,
                            color=BG, font_size="16sp")
        self.mode.bind(text=self.change_mode)
        self.root_box.add_widget(self.mode)
        self.content = BoxLayout(orientation="vertical", spacing=dp(8))
        self.root_box.add_widget(self.content)
        self.show_calculator()
        return self.root_box

    def make_label(self, text, size=16, height=38, color=TEXT):
        return Label(text=text, color=color, font_size=f"{size}sp",
                     size_hint_y=None, height=dp(height))

    def make_button(self, text, callback, color=BTN, font_size=20):
        b = Button(text=text, font_size=f"{font_size}sp", background_normal="",
                   background_color=color, color=TEXT)
        b.bind(on_release=lambda *_: callback(text))
        return b

    def change_mode(self, spinner, mode):
        self.content.clear_widgets()
        if mode == "Calculator":
            self.show_calculator()
        elif mode == "BMI Calculator":
            self.show_bmi()
        else:
            self.show_age()

    def show_calculator(self):
        self.content.clear_widgets()
        self.expression = "0"
        self.display = Label(text="0", color=TEXT, font_size="34sp",
                             halign="right", valign="middle", size_hint_y=None,
                             height=dp(92), text_size=(Window.width - dp(35), None))
        self.content.add_widget(self.display)
        self.small_result = self.make_label("Ready", 13, 24, MUTED)
        self.content.add_widget(self.small_result)
        grid = GridLayout(cols=4, spacing=dp(6), size_hint_y=1)
        keys = [
            ("AC", DANGER), ("⌫", DANGER), ("(", BTN), (")", BTN),
            ("7", BTN), ("8", BTN), ("9", BTN), ("÷", ACCENT),
            ("4", BTN), ("5", BTN), ("6", BTN), ("×", ACCENT),
            ("1", BTN), ("2", BTN), ("3", BTN), ("−", ACCENT),
            ("0", BTN), (".", BTN), ("%", BTN), ("+", ACCENT),
            ("π", BTN), ("^", BTN), (",", BTN), ("=", ACCENT),
        ]
        for key, color in keys:
            grid.add_widget(self.make_button(key, self.press_key, color, 19))
        self.content.add_widget(grid)
        row = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(6))
        row.add_widget(self.make_button("🕘 History", self.show_history, PANEL, 14))
        row.add_widget(self.make_button("±", self.toggle_sign, PANEL, 18))
        self.content.add_widget(row)

    def press_key(self, key):
        if key == "AC":
            self.expression = "0"
            self.small_result.text = "Cleared"
        elif key == "⌫":
            self.expression = self.expression[:-1] or "0"
        elif key == "=":
            try:
                result = safe_calculate(self.expression)
                shown = str(int(result)) if float(result).is_integer() else f"{result:.10g}"
                self.history.insert(0, f"{self.expression} = {shown}")
                self.history = self.history[:30]
                self.expression = shown
                self.small_result.text = "Result"
            except ZeroDivisionError:
                self.small_result.text = "Cannot divide by zero"
            except Exception:
                self.small_result.text = "Invalid expression"
        elif key == "π":
            self.expression = ("3.141592653589793" if self.expression == "0"
                               else self.expression + "3.141592653589793")
        elif key == "−":
            self.expression += "-"
        elif key == ",":
            self.expression += "."
        else:
            self.expression = key if self.expression == "0" else self.expression + key
        self.display.text = self.expression

    def toggle_sign(self, _=None):
        if self.expression.startswith("-"):
            self.expression = self.expression[1:]
        elif self.expression != "0":
            self.expression = "-" + self.expression
        self.display.text = self.expression

    def show_history(self, _=None):
        self.content.clear_widgets()
        self.content.add_widget(self.make_label("🕘 Calculation History", 20, 44))
        scroll = ScrollView()
        items = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(6))
        items.bind(minimum_height=items.setter("height"))
        if not self.history:
            items.add_widget(self.make_label("No calculations yet.", 15, 40, MUTED))
        for item in self.history:
            items.add_widget(self.make_label(item, 15, 42))
        scroll.add_widget(items)
        self.content.add_widget(scroll)
        self.content.add_widget(self.make_button("⬅ Back to Calculator", self.back_to_calc, ACCENT, 16))

    def back_to_calc(self, _=None):
        self.mode.text = "Calculator"
        self.show_calculator()

    def field(self, hint):
        return TextInput(hint_text=hint, multiline=False, input_filter="float",
                         size_hint_y=None, height=dp(48), font_size="18sp",
                         padding=[dp(12), dp(12)], background_color=PANEL,
                         foreground_color=TEXT, hint_text_color=MUTED,
                         cursor_color=ACCENT)

    def show_bmi(self):
        self.content.clear_widgets()
        self.content.add_widget(self.make_label("⚖️ BMI Calculator", 22, 48))
        self.content.add_widget(self.make_label("Enter your details. BMI is a screening estimate.", 13, 36, MUTED))
        self.weight = self.field("Weight in kilograms (e.g. 65)")
        self.height = self.field("Height in centimeters (e.g. 170)")
        self.content.add_widget(self.weight)
        self.content.add_widget(self.height)
        self.bmi_result = self.make_label("Your BMI will appear here.", 17, 70)
        self.content.add_widget(self.bmi_result)
        self.content.add_widget(self.make_button("Calculate BMI", self.calculate_bmi, ACCENT, 18))

    def calculate_bmi(self, _=None):
        try:
            kg, cm = float(self.weight.text), float(self.height.text)
            if kg <= 0 or cm <= 0 or kg > 500 or cm > 300:
                raise ValueError()
            bmi = kg / ((cm / 100) ** 2)
            self.bmi_result.text = f"BMI: {bmi:.1f}\nThis is a general estimate, not a diagnosis."
        except Exception:
            self.bmi_result.text = "Please enter valid weight and height."

    def show_age(self):
        self.content.clear_widgets()
        self.content.add_widget(self.make_label("🎂 Age Calculator", 22, 48))
        self.content.add_widget(self.make_label("Enter your date of birth (YYYY-MM-DD)", 14, 36, MUTED))
        self.birth = TextInput(hint_text="2005-08-21", multiline=False, size_hint_y=None,
                               height=dp(48), font_size="18sp", padding=[dp(12), dp(12)],
                               background_color=PANEL, foreground_color=TEXT,
                               hint_text_color=MUTED, cursor_color=ACCENT)
        self.content.add_widget(self.birth)
        self.age_result = self.make_label("Your age will appear here.", 18, 70)
        self.content.add_widget(self.age_result)
        self.content.add_widget(self.make_button("Calculate Age", self.calculate_age, ACCENT, 18))

    def calculate_age(self, _=None):
        try:
            y, m, d = map(int, self.birth.text.strip().split("-"))
            born = date(y, m, d)
            today = date.today()
            if born > today:
                raise ValueError()
            years = today.year - born.year
            months = today.month - born.month
            days = today.day - born.day
            if days < 0:
                months -= 1
                # days in previous month
                prev_month = today.month - 1 or 12
                prev_year = today.year if today.month > 1 else today.year - 1
                days += (date(today.year, today.month, 1) - date(prev_year, prev_month, 1)).days
            if months < 0:
                years -= 1
                months += 12
            self.age_result.text = f"Age: {years} years, {months} months, {days} days"
        except Exception:
            self.age_result.text = "Use a valid date in YYYY-MM-DD format."

if __name__ == "__main__":
    CalculatorPro().run()
