import requests
import streamlit as st
from typing import Optional, Dict, Any
import base64
import json

class WordPressAuth:
    """Handle WordPress authentication and API requests"""
    
    def __init__(self, wp_url: str, username: str, app_password: str):
        self.wp_url = wp_url.rstrip('/')
        self.username = username
        self.app_password = app_password
        self.session = requests.Session()
        self.session.auth = (username, app_password)
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
    
    def test_connection(self) -> bool:
        """Test connection to WordPress site"""
        try:
            response = self.session.get(
                f"{self.wp_url}/wp-json/wp/v2/users/me",
                timeout=10
            )
            return response.status_code == 200
        except Exception as e:
            st.error(f"Connection error: {str(e)}")
            return False
    
    def get_user_info(self) -> Optional[Dict[str, Any]]:
        """Get current user information"""
        try:
            response = self.session.get(
                f"{self.wp_url}/wp-json/wp/v2/users/me",
                timeout=10
            )
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            st.error(f"Error fetching user info: {str(e)}")
            return None
    
    def get_site_info(self) -> Optional[Dict[str, Any]]:
        """Get WordPress site information"""
        try:
            response = self.session.get(
                f"{self.wp_url}/wp-json/",
                timeout=10
            )
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            st.error(f"Error fetching site info: {str(e)}")
            return None
    
    def make_request(self, endpoint: str, method: str = 'GET', data: Optional[Dict] = None) -> Optional[Dict]:
        """Make authenticated request to WordPress API"""
        try:
            url = f"{self.wp_url}/wp-json/{endpoint}"
            
            if method.upper() == 'GET':
                response = self.session.get(url, timeout=10)
            elif method.upper() == 'POST':
                response = self.session.post(url, json=data, timeout=10)
            elif method.upper() == 'PUT':
                response = self.session.put(url, json=data, timeout=10)
            elif method.upper() == 'DELETE':
                response = self.session.delete(url, timeout=10)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            if response.status_code in [200, 201]:
                return response.json()
            else:
                st.error(f"API request failed: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            st.error(f"Request error: {str(e)}")
            return None

class WPProjectManagerAPI:
    """Handle WP Project Manager Pro API interactions"""
    
    def __init__(self, auth: WordPressAuth):
        self.auth = auth
        self.namespace = "wp-project-manager/v1"  # Assumed namespace
    
    def get_projects(self) -> Optional[list]:
        """Get all projects"""
        # Try different possible endpoints for WP Project Manager Pro
        possible_endpoints = [
            f"{self.namespace}/projects",
            "wp-project-manager/v1/projects",
            "cpm/v1/projects",  # Alternative namespace
            "wp/v2/cpm_project"  # Custom post type approach
        ]
        
        for endpoint in possible_endpoints:
            result = self.auth.make_request(endpoint)
            if result is not None:
                return result if isinstance(result, list) else [result]
        
        # If no specific endpoint works, try to get custom post type
        return self._get_custom_post_type('cpm_project')
    
    def get_tasks(self, project_id: Optional[int] = None) -> Optional[list]:
        """Get tasks, optionally filtered by project"""
        possible_endpoints = [
            f"{self.namespace}/tasks",
            "wp-project-manager/v1/tasks",
            "cpm/v1/tasks",
            "wp/v2/cpm_task"
        ]
        
        for endpoint in possible_endpoints:
            if project_id:
                endpoint += f"?project_id={project_id}"
            result = self.auth.make_request(endpoint)
            if result is not None:
                return result if isinstance(result, list) else [result]
        
        return self._get_custom_post_type('cpm_task')
    
    def get_milestones(self, project_id: Optional[int] = None) -> Optional[list]:
        """Get milestones, optionally filtered by project"""
        possible_endpoints = [
            f"{self.namespace}/milestones",
            "wp-project-manager/v1/milestones",
            "cpm/v1/milestones",
            "wp/v2/cpm_milestone"
        ]
        
        for endpoint in possible_endpoints:
            if project_id:
                endpoint += f"?project_id={project_id}"
            result = self.auth.make_request(endpoint)
            if result is not None:
                return result if isinstance(result, list) else [result]
        
        return self._get_custom_post_type('cpm_milestone')
    
    def get_team_members(self, project_id: Optional[int] = None) -> Optional[list]:
        """Get team members, optionally filtered by project"""
        possible_endpoints = [
            f"{self.namespace}/users",
            "wp-project-manager/v1/users",
            "cpm/v1/users"
        ]
        
        for endpoint in possible_endpoints:
            if project_id:
                endpoint += f"?project_id={project_id}"
            result = self.auth.make_request(endpoint)
            if result is not None:
                return result if isinstance(result, list) else [result]
        
        # Fallback to WordPress users
        return self.auth.make_request("wp/v2/users")
    
    def _get_custom_post_type(self, post_type: str) -> Optional[list]:
        """Get posts of a specific custom post type"""
        return self.auth.make_request(f"wp/v2/{post_type}")
    
    def create_project(self, project_data: Dict[str, Any]) -> Optional[Dict]:
        """Create a new project"""
        possible_endpoints = [
            f"{self.namespace}/projects",
            "wp-project-manager/v1/projects",
            "cpm/v1/projects"
        ]
        
        for endpoint in possible_endpoints:
            result = self.auth.make_request(endpoint, method='POST', data=project_data)
            if result is not None:
                return result
        
        return None
    
    def create_task(self, task_data: Dict[str, Any]) -> Optional[Dict]:
        """Create a new task"""
        possible_endpoints = [
            f"{self.namespace}/tasks",
            "wp-project-manager/v1/tasks",
            "cpm/v1/tasks"
        ]
        
        for endpoint in possible_endpoints:
            result = self.auth.make_request(endpoint, method='POST', data=task_data)
            if result is not None:
                return result
        
        return None
    
    def update_task_status(self, task_id: int, status: str) -> Optional[Dict]:
        """Update task status"""
        task_data = {'status': status}
        possible_endpoints = [
            f"{self.namespace}/tasks/{task_id}",
            f"wp-project-manager/v1/tasks/{task_id}",
            f"cpm/v1/tasks/{task_id}"
        ]
        
        for endpoint in possible_endpoints:
            result = self.auth.make_request(endpoint, method='PUT', data=task_data)
            if result is not None:
                return result
        
        return None

def get_auth_instance() -> Optional[WordPressAuth]:
    """Get authenticated WordPress instance from session state"""
    if (st.session_state.get('authenticated', False) and 
        st.session_state.get('wp_url') and 
        st.session_state.get('username') and 
        st.session_state.get('app_password')):
        
        return WordPressAuth(
            st.session_state.wp_url,
            st.session_state.username,
            st.session_state.app_password
        )
    return None

def get_project_manager_api() -> Optional[WPProjectManagerAPI]:
    """Get WP Project Manager API instance"""
    auth = get_auth_instance()
    if auth:
        return WPProjectManagerAPI(auth)
    return None
