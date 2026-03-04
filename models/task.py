from datetime import datetime

class Task:
    """Task model with title, status, and assigned_to"""
    
    def __init__(self, title, assigned_to="", status="pending"):
        self.id = str(datetime.now().timestamp())
        self.title = title
        self.assigned_to = assigned_to  # User name or ID
        self.status = status  # pending, in_progress, completed
        self.created_at = datetime.now()
        self.completed_at = None
    
    def complete(self):
        """Mark task as complete"""
        self.status = "completed"
        self.completed_at = datetime.now()
        return True
    
    def to_dict(self):
        """Convert task to dictionary for JSON storage"""
        return {
            'id': self.id,
            'title': self.title,
            'assigned_to': self.assigned_to,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }
    
    @classmethod
    def from_dict(cls, data):
        """Create task from dictionary"""
        task = cls(
            title=data['title'],
            assigned_to=data.get('assigned_to', ''),
            status=data.get('status', 'pending')
        )
        task.id = data['id']
        if data.get('created_at'):
            task.created_at = datetime.fromisoformat(data['created_at'])
        if data.get('completed_at'):
            task.completed_at = datetime.fromisoformat(data['completed_at'])
        return task
