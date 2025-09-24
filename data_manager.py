import streamlit as st
import pandas as pd
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import json
from auth import get_project_manager_api, get_auth_instance

class DataManager:
    """Handle data fetching and caching for WP Project Manager Pro"""
    
    def __init__(self):
        self.api = get_project_manager_api()
        self.auth = get_auth_instance()
    
    @st.cache_data(ttl=300)  # Cache for 5 minutes
    def get_projects_data(_self) -> List[Dict[str, Any]]:
        """Get projects data with caching"""
        if not _self.api:
            return _self._get_sample_projects()
        
        projects = _self.api.get_projects()
        if projects:
            return projects
        else:
            # Return sample data if API fails
            return _self._get_sample_projects()
    
    @st.cache_data(ttl=300)
    def get_tasks_data(_self, project_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get tasks data with caching"""
        if not _self.api:
            return _self._get_sample_tasks()
        
        tasks = _self.api.get_tasks(project_id)
        if tasks:
            return tasks
        else:
            return _self._get_sample_tasks()
    
    @st.cache_data(ttl=300)
    def get_milestones_data(_self, project_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get milestones data with caching"""
        if not _self.api:
            return _self._get_sample_milestones()
        
        milestones = _self.api.get_milestones(project_id)
        if milestones:
            return milestones
        else:
            return _self._get_sample_milestones()
    
    @st.cache_data(ttl=600)  # Cache for 10 minutes
    def get_team_members_data(_self, project_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get team members data with caching"""
        if not _self.api:
            return _self._get_sample_team_members()
        
        members = _self.api.get_team_members(project_id)
        if members:
            return members
        else:
            return _self._get_sample_team_members()
    
    def get_dashboard_metrics(self) -> Dict[str, Any]:
        """Calculate dashboard metrics"""
        projects = self.get_projects_data()
        tasks = self.get_tasks_data()
        team_members = self.get_team_members_data()
        
        # Calculate metrics
        total_projects = len(projects)
        completed_tasks = len([t for t in tasks if self._is_task_completed(t)])
        total_tasks = len(tasks)
        active_members = len(team_members)
        
        # Calculate progress percentages
        project_progress = []
        for project in projects:
            project_tasks = [t for t in tasks if self._get_task_project_id(t) == self._get_project_id(project)]
            if project_tasks:
                completed = len([t for t in project_tasks if self._is_task_completed(t)])
                progress = (completed / len(project_tasks)) * 100
            else:
                progress = 0
            project_progress.append({
                'name': self._get_project_title(project),
                'progress': progress,
                'total_tasks': len(project_tasks),
                'completed_tasks': completed
            })
        
        return {
            'total_projects': total_projects,
            'completed_tasks': completed_tasks,
            'total_tasks': total_tasks,
            'active_members': active_members,
            'completion_rate': (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0,
            'project_progress': project_progress
        }
    
    def get_projects_dataframe(self) -> pd.DataFrame:
        """Convert projects data to DataFrame"""
        projects = self.get_projects_data()
        
        df_data = []
        for project in projects:
            df_data.append({
                'ID': self._get_project_id(project),
                'Title': self._get_project_title(project),
                'Status': self._get_project_status(project),
                'Created': self._get_project_date(project),
                'Description': self._get_project_description(project)
            })
        
        return pd.DataFrame(df_data)
    
    def get_tasks_dataframe(self, project_id: Optional[int] = None) -> pd.DataFrame:
        """Convert tasks data to DataFrame"""
        tasks = self.get_tasks_data(project_id)
        
        df_data = []
        for task in tasks:
            df_data.append({
                'ID': self._get_task_id(task),
                'Title': self._get_task_title(task),
                'Status': self._get_task_status(task),
                'Priority': self._get_task_priority(task),
                'Assignee': self._get_task_assignee(task),
                'Due Date': self._get_task_due_date(task),
                'Project ID': self._get_task_project_id(task)
            })
        
        return pd.DataFrame(df_data)
    
    # Helper methods to extract data from different API response formats
    def _get_project_id(self, project: Dict) -> int:
        return project.get('id', project.get('ID', 0))
    
    def _get_project_title(self, project: Dict) -> str:
        return project.get('title', project.get('post_title', project.get('name', 'Untitled Project')))
    
    def _get_project_status(self, project: Dict) -> str:
        return project.get('status', project.get('post_status', 'active'))
    
    def _get_project_date(self, project: Dict) -> str:
        return project.get('date', project.get('post_date', project.get('created_at', '')))
    
    def _get_project_description(self, project: Dict) -> str:
        return project.get('description', project.get('post_content', project.get('excerpt', '')))
    
    def _get_task_id(self, task: Dict) -> int:
        return task.get('id', task.get('ID', 0))
    
    def _get_task_title(self, task: Dict) -> str:
        return task.get('title', task.get('post_title', task.get('name', 'Untitled Task')))
    
    def _get_task_status(self, task: Dict) -> str:
        return task.get('status', task.get('post_status', task.get('task_status', 'pending')))
    
    def _get_task_priority(self, task: Dict) -> str:
        return task.get('priority', task.get('task_priority', 'normal'))
    
    def _get_task_assignee(self, task: Dict) -> str:
        assignee = task.get('assignee', task.get('assigned_to', {}))
        if isinstance(assignee, dict):
            return assignee.get('name', assignee.get('display_name', 'Unassigned'))
        return str(assignee) if assignee else 'Unassigned'
    
    def _get_task_due_date(self, task: Dict) -> str:
        return task.get('due_date', task.get('deadline', ''))
    
    def _get_task_project_id(self, task: Dict) -> int:
        return task.get('project_id', task.get('post_parent', 0))
    
    def _is_task_completed(self, task: Dict) -> bool:
        status = self._get_task_status(task).lower()
        return status in ['completed', 'complete', 'done', 'finished']
    
    # Sample data methods for when API is not available
    def _get_sample_projects(self) -> List[Dict[str, Any]]:
        """Return sample projects data"""
        return [
            {
                'id': 1,
                'title': 'Website Redesign',
                'status': 'active',
                'description': 'Complete redesign of company website',
                'date': '2024-01-15T00:00:00',
                'progress': 75
            },
            {
                'id': 2,
                'title': 'Mobile App Development',
                'status': 'active',
                'description': 'Native mobile app for iOS and Android',
                'date': '2024-02-01T00:00:00',
                'progress': 45
            },
            {
                'id': 3,
                'title': 'Marketing Campaign',
                'status': 'active',
                'description': 'Q2 digital marketing campaign',
                'date': '2024-03-01T00:00:00',
                'progress': 90
            },
            {
                'id': 4,
                'title': 'Database Migration',
                'status': 'planning',
                'description': 'Migrate legacy database to new system',
                'date': '2024-03-15T00:00:00',
                'progress': 30
            }
        ]
    
    def _get_sample_tasks(self) -> List[Dict[str, Any]]:
        """Return sample tasks data"""
        return [
            {
                'id': 1,
                'title': 'Design Homepage Mockup',
                'status': 'completed',
                'priority': 'high',
                'assignee': 'John Doe',
                'due_date': '2024-01-20',
                'project_id': 1
            },
            {
                'id': 2,
                'title': 'Implement Navigation',
                'status': 'in_progress',
                'priority': 'medium',
                'assignee': 'Jane Smith',
                'due_date': '2024-01-25',
                'project_id': 1
            },
            {
                'id': 3,
                'title': 'Setup Development Environment',
                'status': 'completed',
                'priority': 'high',
                'assignee': 'Mike Johnson',
                'due_date': '2024-02-05',
                'project_id': 2
            },
            {
                'id': 4,
                'title': 'Create User Authentication',
                'status': 'pending',
                'priority': 'high',
                'assignee': 'Sarah Wilson',
                'due_date': '2024-02-15',
                'project_id': 2
            },
            {
                'id': 5,
                'title': 'Content Strategy',
                'status': 'completed',
                'priority': 'medium',
                'assignee': 'Tom Brown',
                'due_date': '2024-03-05',
                'project_id': 3
            }
        ]
    
    def _get_sample_milestones(self) -> List[Dict[str, Any]]:
        """Return sample milestones data"""
        return [
            {
                'id': 1,
                'title': 'Design Phase Complete',
                'project_id': 1,
                'due_date': '2024-01-30',
                'status': 'completed'
            },
            {
                'id': 2,
                'title': 'Beta Release',
                'project_id': 2,
                'due_date': '2024-04-01',
                'status': 'pending'
            },
            {
                'id': 3,
                'title': 'Campaign Launch',
                'project_id': 3,
                'due_date': '2024-03-20',
                'status': 'completed'
            }
        ]
    
    def _get_sample_team_members(self) -> List[Dict[str, Any]]:
        """Return sample team members data"""
        return [
            {
                'id': 1,
                'name': 'John Doe',
                'email': 'john@example.com',
                'role': 'Project Manager'
            },
            {
                'id': 2,
                'name': 'Jane Smith',
                'email': 'jane@example.com',
                'role': 'Developer'
            },
            {
                'id': 3,
                'name': 'Mike Johnson',
                'email': 'mike@example.com',
                'role': 'Developer'
            },
            {
                'id': 4,
                'name': 'Sarah Wilson',
                'email': 'sarah@example.com',
                'role': 'Designer'
            },
            {
                'id': 5,
                'name': 'Tom Brown',
                'email': 'tom@example.com',
                'role': 'Marketing'
            }
        ]

# Global instance
@st.cache_resource
def get_data_manager():
    """Get cached data manager instance"""
    return DataManager()
