from flask import Flask, request, jsonify
import numpy as np
import sqlite3
import json

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('functions.db', check_same_thread=False)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS functions
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  function_type TEXT NOT NULL,
                  a REAL NOT NULL,
                  b REAL NOT NULL,
                  c REAL NOT NULL,
                  data TEXT NOT NULL,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    conn.commit()
    conn.close()

def generate_data(function_type, a, b, c, num_points=1000):
    x = np.linspace(-10, 10, num_points)
    
    if function_type == 'sin':
        y = a * np.sin(b * x) + c
    elif function_type == 'quadratic':
        y = a * x**2 + b * x + c
    elif function_type == 'rational':
        x = np.where(x == 0, 0.001, x)
        y = (a / (b * x)) + c
    else:
        raise ValueError("Unknown function type")
    
    return x.tolist(), y.tolist()

@app.route('/generate', methods=['GET'])
def generate_function():
    try:
        function_type = request.args.get('function_type')
        a = float(request.args.get('a'))
        b = float(request.args.get('b'))
        c = float(request.args.get('c'))
        
        x_data, y_data = generate_data(function_type, a, b, c)
        
        conn = sqlite3.connect('functions.db', check_same_thread=False)
        cursor = conn.cursor()
        cursor.execute('''INSERT INTO functions (function_type, a, b, c, data)
                          VALUES (?, ?, ?, ?, ?)''',
                       (function_type, a, b, c, json.dumps({'x': x_data, 'y': y_data})))
        function_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return jsonify({
            'status': 'success',
            'function_id': function_id,
            'function_type': function_type,
            'a': a, 'b': b, 'c': c,
            'data_points': len(x_data)
        })
    
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/data', methods=['GET'])
def get_data():
    try:
        function_id = request.args.get('function_id')
        
        conn = sqlite3.connect('functions.db', check_same_thread=False)
        cursor = conn.cursor()
        
        if function_id:
            cursor.execute('''SELECT * FROM functions WHERE id = ?''', (function_id,))
        else:
            cursor.execute('''SELECT * FROM functions ORDER BY created_at DESC''')
        
        functions = cursor.fetchall()
        conn.close()
        
        result = []
        for func in functions:
            result.append({
                'id': func[0],
                'function_type': func[1],
                'a': func[2],
                'b': func[3],
                'c': func[4],
                'data': json.loads(func[5]),
                'created_at': func[6]
            })
        
        return jsonify({'status': 'success', 'data': result})
    
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/')
def home():
    return """
    <h1>Function Generator Server</h1>
    <p>Доступные endpoints:</p>
    <ul>
        <li><b>/generate</b> - генерация данных функции</li>
        <li><b>/data</b> - получение данных из БД</li>
    </ul>
    <p>Пример запроса: /generate?function_type=sin&a=1&b=2&c=0</p>
    """

if __name__ == '__main__':
    init_db()
    print("Сервер запущен на http://localhost:5000")
    print("Для остановки сервера нажмите Ctrl+C")
    app.run(debug=True, host='0.0.0.0', port=5000)