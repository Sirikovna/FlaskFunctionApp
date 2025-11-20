import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import requests
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class FunctionClient:
    def __init__(self, root):
        self.root = root
        self.root.title("Клиент для генерации функций")
        self.root.geometry("1000x700")
        
        self.server_url = "http://localhost:5000"
        self.create_widgets()
        self.current_data = None
        
    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Фрейм параметров
        input_frame = ttk.LabelFrame(main_frame, text="Параметры функции", padding="10")
        input_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(input_frame, text="Тип функции:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.function_type = tk.StringVar(value="sin")
        function_combo = ttk.Combobox(input_frame, textvariable=self.function_type, 
                                    values=["sin", "quadratic", "rational"], state="readonly")
        function_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        
        ttk.Label(input_frame, text="Коэффициент a:").grid(row=1, column=0, sticky=tk.W, padx=(0, 10))
        self.coef_a = tk.StringVar(value="1.0")
        ttk.Entry(input_frame, textvariable=self.coef_a).grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        
        ttk.Label(input_frame, text="Коэффициент b:").grid(row=2, column=0, sticky=tk.W, padx=(0, 10))
        self.coef_b = tk.StringVar(value="1.0")
        ttk.Entry(input_frame, textvariable=self.coef_b).grid(row=2, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        
        ttk.Label(input_frame, text="Коэффициент c:").grid(row=3, column=0, sticky=tk.W, padx=(0, 10))
        self.coef_c = tk.StringVar(value="0.0")
        ttk.Entry(input_frame, textvariable=self.coef_c).grid(row=3, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        
        input_frame.columnconfigure(1, weight=1)
        
        # Кнопки
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Button(button_frame, text="Сгенерировать данные", 
                  command=self.generate_data).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Загрузить данные", 
                  command=self.load_data).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Построить график", 
                  command=self.plot_data).pack(side=tk.LEFT)
        
        # Вывод текста
        self.text_output = scrolledtext.ScrolledText(main_frame, width=60, height=15)
        self.text_output.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # График
        self.plot_frame = ttk.LabelFrame(main_frame, text="График функции")
        self.plot_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        main_frame.rowconfigure(2, weight=1)
        main_frame.rowconfigure(3, weight=2)
        main_frame.columnconfigure(1, weight=1)
        
    def log_message(self, message):
        self.text_output.insert(tk.END, message + "\n")
        self.text_output.see(tk.END)
        
    def generate_data(self):
        try:
            function_type = self.function_type.get()
            a = float(self.coef_a.get())
            b = float(self.coef_b.get())
            c = float(self.coef_c.get())
            
            params = {
                'function_type': function_type,
                'a': a,
                'b': b,
                'c': c
            }
            
            self.log_message(f"Отправка запроса: {function_type}, a={a}, b={b}, c={c}")
            
            response = requests.get(f"{self.server_url}/generate", params=params)
            result = response.json()
            
            if result['status'] == 'success':
                self.log_message(f"Успешно! ID: {result['function_id']}, точек: {result['data_points']}")
            else:
                self.log_message(f"Ошибка: {result['message']}")
                
        except requests.exceptions.ConnectionError:
            messagebox.showerror("Ошибка", "Не удается подключиться к серверу. Запустите server.py")
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректные значения коэффициентов")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка: {str(e)}")
            
    def load_data(self):
        try:
            self.log_message("Загрузка данных с сервера...")
            
            response = requests.get(f"{self.server_url}/data")
            result = response.json()
            
            if result['status'] == 'success':
                data = result['data']
                self.log_message(f"Загружено функций: {len(data)}")
                
                for func in data:
                    self.log_message(f"ID: {func['id']}, Тип: {func['function_type']}, "
                                   f"a={func['a']}, b={func['b']}, c={func['c']}")
                
                if data:
                    self.current_data = data[-1]
                    self.log_message(f"Текущие данные: ID {self.current_data['id']}")
                else:
                    self.current_data = None
                    self.log_message("Нет данных")
            else:
                self.log_message(f"Ошибка: {result['message']}")
                
        except requests.exceptions.ConnectionError:
            messagebox.showerror("Ошибка", "Не удается подключиться к серверу")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка: {str(e)}")
            
    def plot_data(self):
        if not self.current_data:
            messagebox.showwarning("Предупреждение", "Сначала загрузите данные")
            return
            
        try:
            for widget in self.plot_frame.winfo_children():
                widget.destroy()
                
            fig, ax = plt.subplots(figsize=(8, 4))
            
            data = self.current_data['data']
            x = data['x']
            y = data['y']
            
            ax.plot(x, y, 'b-', linewidth=1)
            ax.set_title(f"Функция: {self.get_function_formula()}")
            ax.set_xlabel('X')
            ax.set_ylabel('Y')
            ax.grid(True, alpha=0.3)
            
            canvas = FigureCanvasTkAgg(fig, self.plot_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
            
            self.log_message("График построен")
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка графика: {str(e)}")
            
    def get_function_formula(self):
        func_type = self.current_data['function_type']
        a = self.current_data['a']
        b = self.current_data['b']
        c = self.current_data['c']
        
        if func_type == 'sin':
            return f"y = {a}·sin({b}x) + {c}"
        elif func_type == 'quadratic':
            return f"y = {a}x² + {b}x + {c}"
        elif func_type == 'rational':
            return f"y = {a}/({b}x) + {c}"

if __name__ == "__main__":
    root = tk.Tk()
    app = FunctionClient(root)
    root.mainloop()