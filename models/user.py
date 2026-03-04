from datetime import datetime
from .project import Project

class User:
    """User model with name, email, and projects"""
    
    def __init__(self, name, email=""):
        self.id = str(datetime.now().timestamp())
        self.name = name
        self.email = email
        self.projects = []  # List of Project objects
        self.created_at = datetime.now()
    
    def add_project(self, project):
        """Add a project to this user"""
        self.projects.append(project)
        return project
    
    def get_project(self, project_id):
        """Find a project by ID"""
        for project in self.projects:
            if project.id == project_id or project.id.endswith(project_id):
                return project
        return None
    
    def to_dict(self):
        """Convert user to dictionary for JSON storage"""
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'projects': [project.to_dict() for project in self.projects]
        }
    
    @classmethod
    def from_dict(cls, data):
        """Create user from dictionary"""
        user = cls(
            name=data['name'],
            email=data.get('email', '')
        )
        user.id = data['id']
        if data.get('created_at'):
            user.created_at = datetime.fromisoformat(data['created_at'])
        
        # Recreate projects
        for project_data in data.get('projects', []):
            user.projects.append(Project.from_dict(project_data))
        
        return user