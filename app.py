from flask import Flask, request, jsonify, render_template
import json
import os
from datetime import datetime

app = Flask(__name__)


class ToDo:
    def __init__(self, titel, beschreibung="", status="offen", todo_id=None):    
        self.id = todo_id if todo_id else "1"
        self.titel = titel
        self.beschreibung = beschreibung
        self.status = status
        self.erstellt_am = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        self.aktualisiert_am = self.erstellt_am
    
    def to_dict(self):
        return {
            'id': self.id,
            'titel': self.titel,
            'beschreibung': self.beschreibung,
            'status': self.status,
            'erstellt_am': self.erstellt_am,
            'aktualisiert_am': self.aktualisiert_am
        }
    
    @classmethod
    def from_dict(cls, data):
        todo = cls(data['titel'], data.get('beschreibung', ''), data.get('status', 'offen'), data['id'])
        todo.erstellt_am = data.get('erstellt_am', datetime.now().strftime("%d.%m.%Y %H:%M:%S"))
        todo.aktualisiert_am = data.get('aktualisiert_am', todo.erstellt_am)
        return todo
    
    def update(self, titel=None, beschreibung=None, status=None):        
        changed = False
        if titel and titel != self.titel:
            self.titel = titel
            changed = True
        if beschreibung is not None and beschreibung != self.beschreibung:
            self.beschreibung = beschreibung
            changed = True
        if status and status != self.status:
            self.status = status
            changed = True       
        
        if changed:
            self.aktualisiert_am = datetime.now().strftime("%d.%m.%Y %H:%M:%S")


class ToDoManager:
    def __init__(self, json_file="todos.json"):
        self.json_file = json_file
        self.todos = []
        self.next_id = 1
        self.load_todos()
    
    def load_todos(self):
        if os.path.exists(self.json_file):
            try:
                with open(self.json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.todos = [ToDo.from_dict(todo_data) for todo_data in data]                    
                    if self.todos:
                        max_id = max(int(todo.id) for todo in self.todos)
                        self.next_id = max_id + 1
            except Exception as e:
                print(f"Fehler beim Laden: {e} - starte mit leerer Liste")
                self.todos = []
        else:
            self.todos = []
    
    def save_todos(self):
        try:
            with open(self.json_file, 'w', encoding='utf-8') as f:
                json.dump([todo.to_dict() for todo in self.todos], f, 
                         ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Speichern fehlgeschlagen: {e}")
    
    def create_todo(self, titel, beschreibung="", status="offen"):
        todo = ToDo(titel, beschreibung, status, str(self.next_id))
        self.todos.append(todo)
        self.next_id += 1
        self.save_todos()
        return todo
    
    def get_todo(self, todo_id):
        for todo in self.todos:
            if todo.id == todo_id:
                return todo
        return None
    
    def get_all_todos(self, status_filter=None):
        if status_filter:
            return [todo for todo in self.todos if todo.status == status_filter]
        return self.todos
    
    def update_todo(self, todo_id, titel=None, beschreibung=None, status=None):
        todo = self.get_todo(todo_id)
        if todo:
            todo.update(titel, beschreibung, status)
            self.save_todos()
        return todo
    
    def delete_todo(self, todo_id):
        for i, todo in enumerate(self.todos):
            if todo.id == todo_id:
                del self.todos[i]
                self.save_todos()
                return True
        return False
    
    def get_statistics(self):
        total = len(self.todos)
        status_counts = {}
        for todo in self.todos:
            status_counts[todo.status] = status_counts.get(todo.status, 0) + 1
        
      
        return {
            'gesamt': total,
            'status_verteilung': status_counts
        }


todo_manager = ToDoManager()

# Flask Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/todos', methods=['GET'])
def get_todos():
    status_filter = request.args.get('status')
    todos = todo_manager.get_all_todos(status_filter)
    return jsonify([todo.to_dict() for todo in todos])

@app.route('/todos/<todo_id>', methods=['GET'])
def get_todo(todo_id):
    todo = todo_manager.get_todo(todo_id)
    if todo:
        return jsonify(todo.to_dict())
    return jsonify({'error': 'ToDo nicht gefunden'}), 404

@app.route('/todos', methods=['POST'])
def create_todo():
    data = request.get_json()
    
    if not data or 'titel' not in data:
        return jsonify({'error': 'Titel fehlt'}), 400
    
    titel = data['titel']
    beschreibung = data.get('beschreibung', '')
    status = data.get('status', 'offen')
    
    if status not in ['offen', 'in Bearbeitung', 'erledigt']:
        return jsonify({'error': 'Falscher Status'}), 400
    
    todo = todo_manager.create_todo(titel, beschreibung, status)
    return jsonify(todo.to_dict()), 201

@app.route('/todos/<todo_id>', methods=['PUT'])
def update_todo(todo_id):
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'Keine Daten'}), 400
    
    titel = data.get('titel')
    beschreibung = data.get('beschreibung')
    status = data.get('status')
    
    if status and status not in ['offen', 'in Bearbeitung', 'erledigt']:
        return jsonify({'error': 'Falscher Status'}), 400
    
    todo = todo_manager.update_todo(todo_id, titel, beschreibung, status)
    if todo:
        return jsonify(todo.to_dict())
    return jsonify({'error': 'ToDo nicht gefunden'}), 404

@app.route('/todos/<todo_id>', methods=['DELETE'])
def delete_todo(todo_id):
    if todo_manager.delete_todo(todo_id):
        return jsonify({'message': 'Gelöscht'})
    return jsonify({'error': 'ToDo nicht gefunden'}), 404

@app.route('/todos/statistik', methods=['GET'])
def get_statistics():
    stats = todo_manager.get_statistics()
    return jsonify(stats)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
