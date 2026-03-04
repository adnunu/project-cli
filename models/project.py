from datetime import datetime
from .task import Task

class Project:
    """Project model with title, description, due_date, and tasks"""
    
    def __init__(self, title, description="", due_date=None):
        self.id = str(datetime.now().timestamp())
        self.title = title
        self.description = description
        self.due_date = due_date  # Can be string like "2024-12-31"
        self.tasks = []  # List of Task objects
        self.created_at = datetime.now()
    
    def add_task(self, task):
        """Add a task to this project"""
        self.tasks.append(task)
        return task
    
    def get_task(self, task_id):
        """Find a task by ID"""
        for task in self.tasks:
            if task.id == task_id or task.id.endswith(task_id):
                return task
        return None
    
    def remove_task(self, task_id):
        """Remove a task by ID"""
        for i, task in enumerate(self.tasks):
            if task.id == task_id or task.id.endswith(task_id):
                self.tasks.pop(i)
                return True
        return False
    
    def to_dict(self):
        """Convert project to dictionary for JSON storage"""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'due_date': self.due_date,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'tasks': [task.to_dict() for task in self.tasks]
        }
    
    @classmethod
    def from_dict(cls, data):
        """Create project from dictionary"""
        project = cls(
            title=data['title'],
            description=data.get('description', ''),
            due_date=data.get('due_date')
        )
        project.id = data['id']
        if data.get('created_at'):
            project.created_at = datetime.fromisoformat(data['created_at'])
        
        # Recreate tasks
        for task_data in data.get('tasks', []):
            project.tasks.append(Task.from_dict(task_data))
        
        return project