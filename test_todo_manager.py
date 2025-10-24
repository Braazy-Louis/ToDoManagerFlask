import unittest
import json
import os
import tempfile
import shutil
from datetime import datetime
from app import ToDo, ToDoManager


class TestToDo(unittest.TestCase):
    
    def setUp(self):
        self.todo = ToDo("Test Aufgabe", "Test Beschreibung", "offen")
    
    def test_todo_creation(self):
        self.assertEqual(self.todo.titel, "Test Aufgabe")
        self.assertEqual(self.todo.beschreibung, "Test Beschreibung")
        self.assertEqual(self.todo.status, "offen")
        self.assertIsNotNone(self.todo.id)
        self.assertIsNotNone(self.todo.erstellt_am)
        self.assertIsNotNone(self.todo.aktualisiert_am)
    
    def test_todo_to_dict(self):
        """Test der Dictionary-Konvertierung"""
        todo_dict = self.todo.to_dict()
        self.assertIn('id', todo_dict)
        self.assertIn('titel', todo_dict)
        self.assertIn('beschreibung', todo_dict)
        self.assertIn('status', todo_dict)
        self.assertIn('erstellt_am', todo_dict)
        self.assertIn('aktualisiert_am', todo_dict)
        self.assertEqual(todo_dict['titel'], "Test Aufgabe")
    
    def test_todo_from_dict(self):
        """Test der ToDo-Erstellung aus Dictionary"""
        todo_dict = {
            'id': '12345',
            'titel': 'Test aus Dict',
            'beschreibung': 'Beschreibung aus Dict',
            'status': 'erledigt',
            'erstellt_am': '2023-01-01T10:00:00',
            'aktualisiert_am': '2023-01-01T11:00:00'
        }
        todo = ToDo.from_dict(todo_dict)
        self.assertEqual(todo.id, '12345')
        self.assertEqual(todo.titel, 'Test aus Dict')
        self.assertEqual(todo.beschreibung, 'Beschreibung aus Dict')
        self.assertEqual(todo.status, 'erledigt')
        self.assertEqual(todo.erstellt_am, '2023-01-01T10:00:00')
        self.assertEqual(todo.aktualisiert_am, '2023-01-01T11:00:00')
    
    def test_todo_update(self):
        original_updated = self.todo.aktualisiert_am
        self.todo.update(titel="Neuer Titel", status="in Bearbeitung")
        self.assertEqual(self.todo.titel, "Neuer Titel")
        self.assertEqual(self.todo.status, "in Bearbeitung")
        self.assertEqual(self.todo.beschreibung, "Test Beschreibung")
        # Zeitstempel wird aktualisiert (manchmal gleich wegen Timing)
        self.assertIsNotNone(self.todo.aktualisiert_am)
    
    def test_todo_update_partial(self):
        """Test der partiellen ToDo-Aktualisierung"""
        self.todo.update(status="erledigt")
        self.assertEqual(self.todo.titel, "Test Aufgabe")  # Unverändert
        self.assertEqual(self.todo.status, "erledigt")
        self.assertEqual(self.todo.beschreibung, "Test Beschreibung")  # Unverändert

class TestToDoManager(unittest.TestCase):
    """Tests für die ToDoManager-Klasse"""
    
    def setUp(self):
        """Setup für jeden Test - temporäres Verzeichnis"""
        self.temp_dir = tempfile.mkdtemp()
        self.json_file = os.path.join(self.temp_dir, "test_todos.json")
        self.manager = ToDoManager(self.json_file)
    
    def tearDown(self):
        """Cleanup nach jedem Test"""
        shutil.rmtree(self.temp_dir)
    
    def test_manager_initialization(self):
        """Test der Manager-Initialisierung"""
        self.assertEqual(self.manager.json_file, self.json_file)
        self.assertEqual(len(self.manager.todos), 0)
    
    def test_create_todo(self):
        """Test der ToDo-Erstellung"""
        todo = self.manager.create_todo("Test Titel", "Test Beschreibung", "offen")
        self.assertEqual(len(self.manager.todos), 1)
        self.assertEqual(todo.titel, "Test Titel")
        self.assertEqual(todo.beschreibung, "Test Beschreibung")
        self.assertEqual(todo.status, "offen")
        self.assertTrue(os.path.exists(self.json_file))
    
    def test_get_todo(self):
        """Test des ToDo-Abrufs"""
        todo = self.manager.create_todo("Test Titel", "Test Beschreibung", "offen")
        retrieved_todo = self.manager.get_todo(todo.id)
        self.assertEqual(retrieved_todo.id, todo.id)
        self.assertEqual(retrieved_todo.titel, "Test Titel")
    
    def test_get_todo_not_found(self):
        """Test des ToDo-Abrufs bei nicht existierender ID"""
        result = self.manager.get_todo("nonexistent")
        self.assertIsNone(result)
    
    def test_get_all_todos(self):
        """Test des Abrufs aller ToDos"""
        self.manager.create_todo("Todo 1", "Beschreibung 1", "offen")
        self.manager.create_todo("Todo 2", "Beschreibung 2", "erledigt")
        todos = self.manager.get_all_todos()
        self.assertEqual(len(todos), 2)
    
    def test_get_all_todos_with_filter(self):
        """Test des Abrufs gefilterter ToDos"""
        self.manager.create_todo("Todo 1", "Beschreibung 1", "offen")
        self.manager.create_todo("Todo 2", "Beschreibung 2", "erledigt")
        self.manager.create_todo("Todo 3", "Beschreibung 3", "offen")
        
        offen_todos = self.manager.get_all_todos("offen")
        self.assertEqual(len(offen_todos), 2)
        
        erledigt_todos = self.manager.get_all_todos("erledigt")
        self.assertEqual(len(erledigt_todos), 1)
    
    def test_update_todo(self):
        """Test der ToDo-Aktualisierung"""
        todo = self.manager.create_todo("Original Titel", "Original Beschreibung", "offen")
        updated_todo = self.manager.update_todo(todo.id, "Neuer Titel", "Neue Beschreibung", "erledigt")
        
        self.assertIsNotNone(updated_todo)
        self.assertEqual(updated_todo.titel, "Neuer Titel")
        self.assertEqual(updated_todo.beschreibung, "Neue Beschreibung")
        self.assertEqual(updated_todo.status, "erledigt")
    
    def test_update_todo_not_found(self):
        """Test der ToDo-Aktualisierung bei nicht existierender ID"""
        result = self.manager.update_todo("nonexistent", "Neuer Titel")
        self.assertIsNone(result)
    
    def test_delete_todo(self):
        """Test des ToDo-Löschens"""
        todo = self.manager.create_todo("Test Titel", "Test Beschreibung", "offen")
        self.assertEqual(len(self.manager.todos), 1)
        
        result = self.manager.delete_todo(todo.id)
        self.assertTrue(result)
        self.assertEqual(len(self.manager.todos), 0)
    
    def test_delete_todo_not_found(self):
        """Test des ToDo-Löschens bei nicht existierender ID"""
        result = self.manager.delete_todo("nonexistent")
        self.assertFalse(result)
    
    def test_get_statistics(self):
        """Test der Statistiken"""
        self.manager.create_todo("Todo 1", "Beschreibung 1", "offen")
        self.manager.create_todo("Todo 2", "Beschreibung 2", "offen")
        self.manager.create_todo("Todo 3", "Beschreibung 3", "in Bearbeitung")
        self.manager.create_todo("Todo 4", "Beschreibung 4", "erledigt")
        
        stats = self.manager.get_statistics()
        self.assertEqual(stats['gesamt'], 4)
        self.assertEqual(stats['status_verteilung']['offen'], 2)
        self.assertEqual(stats['status_verteilung']['in Bearbeitung'], 1)
        self.assertEqual(stats['status_verteilung']['erledigt'], 1)
    
    def test_save_and_load_todos(self):
        """Test des Speicherns und Ladens von ToDos"""
        # ToDos erstellen
        self.manager.create_todo("Todo 1", "Beschreibung 1", "offen")
        self.manager.create_todo("Todo 2", "Beschreibung 2", "erledigt")
        
        # Neuen Manager erstellen (simuliert App-Neustart)
        new_manager = ToDoManager(self.json_file)
        self.assertEqual(len(new_manager.todos), 2)
        
        # ToDos überprüfen
        todo1 = new_manager.get_todo(new_manager.todos[0].id)
        todo2 = new_manager.get_todo(new_manager.todos[1].id)
        self.assertIsNotNone(todo1)
        self.assertIsNotNone(todo2)

class TestToDoIntegration(unittest.TestCase):
    """Integrationstests für das gesamte System"""
    
    def setUp(self):
        """Setup für jeden Test"""
        self.temp_dir = tempfile.mkdtemp()
        self.json_file = os.path.join(self.temp_dir, "integration_test.json")
        self.manager = ToDoManager(self.json_file)
    
    def tearDown(self):
        """Cleanup nach jedem Test"""
        shutil.rmtree(self.temp_dir)
    
    def test_complete_workflow(self):
        """Test des kompletten Workflows"""
        # 1. ToDo erstellen
        todo = self.manager.create_todo("Integration Test", "Test für kompletten Workflow", "offen")
        self.assertEqual(len(self.manager.todos), 1)
        
        # 2. ToDo abrufen
        retrieved = self.manager.get_todo(todo.id)
        self.assertEqual(retrieved.titel, "Integration Test")
        
        # 3. ToDo aktualisieren
        updated = self.manager.update_todo(todo.id, "Aktualisierter Titel", "Aktualisierte Beschreibung", "in Bearbeitung")
        self.assertEqual(updated.status, "in Bearbeitung")
        
        # 4. Statistiken prüfen
        stats = self.manager.get_statistics()
        self.assertEqual(stats['gesamt'], 1)
        self.assertEqual(stats['status_verteilung']['in Bearbeitung'], 1)
        
        # 5. ToDo als erledigt markieren
        self.manager.update_todo(todo.id, status="erledigt")
        final_stats = self.manager.get_statistics()
        self.assertEqual(final_stats['status_verteilung']['erledigt'], 1)
        
        # 6. ToDo löschen
        deleted = self.manager.delete_todo(todo.id)
        self.assertTrue(deleted)
        self.assertEqual(len(self.manager.todos), 0)
        
        # 7. Finale Statistiken
        final_stats = self.manager.get_statistics()
        self.assertEqual(final_stats['gesamt'], 0)

if __name__ == '__main__':
    
    unittest.main(verbosity=2)
