import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict, List, Any, Optional
from datetime import datetime

def render_metric_card(title: str, value: str, subtitle: str = "", icon: str = "📊"):
    """Render a gold-themed metric card"""
    st.markdown(f"""
    <div class="metric-card">
        <h3>{icon} {title}</h3>
        <h2>{value}</h2>
        <p>{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)

def render_project_card(project: Dict[str, Any], show_actions: bool = True):
    """Render a gold-themed project card"""
    project_id = project.get('ID', project.get('id', 0))
    title = project.get('Title', project.get('title', 'Untitled Project'))
    status = project.get('Status', project.get('status', 'active'))
    description = project.get('Description', project.get('description', ''))
    progress = project.get('progress', 0)
    
    # Status color mapping
    status_colors = {
        'active': '#28a745',
        'completed': '#007bff',
        'on_hold': '#ffc107',
        'planning': '#6c757d'
    }
    status_color = status_colors.get(status.lower(), '#6c757d')
    
    # Progress bar color based on completion
    if progress >= 80:
        progress_color = '#28a745'
    elif progress >= 50:
        progress_color = '#ffc107'
    else:
        progress_color = '#dc3545'
    
    card_html = f"""
    <div class="project-card">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 1rem;">
            <div>
                <h3 style="margin: 0; color: #B8860B;">{title}</h3>
                <span style="background-color: {status_color}; color: white; padding: 0.2rem 0.5rem; border-radius: 12px; font-size: 0.8rem; text-transform: uppercase;">
                    {status}
                </span>
            </div>
            <div style="text-align: right;">
                <div style="font-size: 1.2rem; font-weight: bold; color: {progress_color};">{progress}%</div>
                <div style="font-size: 0.8rem; color: #666;">Complete</div>
            </div>
        </div>
        
        <div style="background-color: #f0f0f0; border-radius: 10px; height: 8px; margin: 1rem 0;">
            <div style="background-color: {progress_color}; height: 100%; border-radius: 10px; width: {progress}%;"></div>
        </div>
        
        <p style="color: #666; margin: 0.5rem 0;">{description[:100]}{'...' if len(description) > 100 else ''}</p>
        
        <div style="margin-top: 1rem; font-size: 0.9rem; color: #888;">
            <strong>ID:</strong> {project_id}
        </div>
    </div>
    """
    
    st.markdown(card_html, unsafe_allow_html=True)
    
    if show_actions:
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button(f"📋 View Tasks", key=f"tasks_{project_id}"):
                st.session_state.selected_project_id = project_id
                st.session_state.current_page = "Tasks"
                st.rerun()
        with col2:
            if st.button(f"📊 Analytics", key=f"analytics_{project_id}"):
                st.session_state.selected_project_id = project_id
                st.session_state.current_page = "Reports"
                st.rerun()
        with col3:
            if st.button(f"⚙️ Settings", key=f"settings_{project_id}"):
                st.info(f"Project settings for {title}")

def render_task_card(task: Dict[str, Any], show_actions: bool = True):
    """Render a gold-themed task card"""
    task_id = task.get('ID', task.get('id', 0))
    title = task.get('Title', task.get('title', 'Untitled Task'))
    status = task.get('Status', task.get('status', 'pending'))
    priority = task.get('Priority', task.get('priority', 'normal'))
    assignee = task.get('Assignee', task.get('assignee', 'Unassigned'))
    due_date = task.get('Due Date', task.get('due_date', ''))
    
    # Status and priority styling
    status_styles = {
        'completed': {'bg': '#d4edda', 'color': '#155724', 'icon': '✅'},
        'in_progress': {'bg': '#fff3cd', 'color': '#856404', 'icon': '🔄'},
        'pending': {'bg': '#f8d7da', 'color': '#721c24', 'icon': '⏳'},
        'on_hold': {'bg': '#e2e3e5', 'color': '#383d41', 'icon': '⏸️'}
    }
    
    priority_styles = {
        'high': {'color': '#dc3545', 'icon': '🔴'},
        'medium': {'color': '#ffc107', 'icon': '🟡'},
        'low': {'color': '#28a745', 'icon': '🟢'},
        'normal': {'color': '#6c757d', 'icon': '⚪'}
    }
    
    status_style = status_styles.get(status.lower(), status_styles['pending'])
    priority_style = priority_styles.get(priority.lower(), priority_styles['normal'])
    
    card_html = f"""
    <div class="task-card">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.5rem;">
            <h4 style="margin: 0; color: #B8860B;">{status_style['icon']} {title}</h4>
            <span style="color: {priority_style['color']}; font-weight: bold;">
                {priority_style['icon']} {priority.upper()}
            </span>
        </div>
        
        <div style="display: flex; justify-content: space-between; align-items: center; margin: 0.5rem 0;">
            <span style="background-color: {status_style['bg']}; color: {status_style['color']}; padding: 0.2rem 0.5rem; border-radius: 8px; font-size: 0.8rem;">
                {status.replace('_', ' ').title()}
            </span>
            <span style="font-size: 0.9rem; color: #666;">
                👤 {assignee}
            </span>
        </div>
        
        <div style="display: flex; justify-content: space-between; align-items: center; font-size: 0.8rem; color: #888;">
            <span><strong>ID:</strong> {task_id}</span>
            {f'<span>📅 Due: {due_date}</span>' if due_date else ''}
        </div>
    </div>
    """
    
    st.markdown(card_html, unsafe_allow_html=True)
    
    if show_actions:
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button(f"✏️ Edit", key=f"edit_task_{task_id}"):
                st.info(f"Edit task: {title}")
        with col2:
            if status.lower() != 'completed':
                if st.button(f"✅ Complete", key=f"complete_task_{task_id}"):
                    st.success(f"Task '{title}' marked as completed!")
        with col3:
            if st.button(f"🗑️ Delete", key=f"delete_task_{task_id}"):
                st.error(f"Delete task: {title}")

def render_team_member_card(member: Dict[str, Any]):
    """Render a gold-themed team member card"""
    member_id = member.get('id', member.get('ID', 0))
    name = member.get('name', member.get('display_name', 'Unknown'))
    email = member.get('email', member.get('user_email', ''))
    role = member.get('role', member.get('roles', ['user'])[0] if member.get('roles') else 'user')
    
    # Role color mapping
    role_colors = {
        'administrator': '#dc3545',
        'project_manager': '#007bff',
        'developer': '#28a745',
        'designer': '#e83e8c',
        'client': '#6c757d'
    }
    role_color = role_colors.get(role.lower(), '#6c757d')
    
    card_html = f"""
    <div style="background: linear-gradient(135deg, #FFF8DC, #FFD700); padding: 1rem; border-radius: 10px; border: 1px solid #B8860B; margin: 0.5rem 0;">
        <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
            <div style="width: 40px; height: 40px; border-radius: 50%; background: linear-gradient(135deg, #FFD700, #FFA500); display: flex; align-items: center; justify-content: center; margin-right: 1rem; font-size: 1.2rem; font-weight: bold; color: #333;">
                {name[0].upper() if name else '?'}
            </div>
            <div>
                <h4 style="margin: 0; color: #B8860B;">{name}</h4>
                <p style="margin: 0; font-size: 0.9rem; color: #666;">{email}</p>
            </div>
        </div>
        
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <span style="background-color: {role_color}; color: white; padding: 0.2rem 0.5rem; border-radius: 12px; font-size: 0.8rem; text-transform: capitalize;">
                {role.replace('_', ' ')}
            </span>
            <span style="font-size: 0.8rem; color: #888;">
                ID: {member_id}
            </span>
        </div>
    </div>
    """
    
    st.markdown(card_html, unsafe_allow_html=True)

def render_milestone_card(milestone: Dict[str, Any]):
    """Render a gold-themed milestone card"""
    milestone_id = milestone.get('id', milestone.get('ID', 0))
    title = milestone.get('title', milestone.get('name', 'Untitled Milestone'))
    due_date = milestone.get('due_date', milestone.get('deadline', ''))
    status = milestone.get('status', 'pending')
    project_id = milestone.get('project_id', 0)
    
    # Status styling
    if status.lower() == 'completed':
        status_color = '#28a745'
        status_icon = '🎯'
    elif status.lower() == 'overdue':
        status_color = '#dc3545'
        status_icon = '⚠️'
    else:
        status_color = '#ffc107'
        status_icon = '📍'
    
    card_html = f"""
    <div style="background: linear-gradient(135deg, #FFFACD, #FFD700); padding: 1rem; border-radius: 10px; border-left: 5px solid {status_color}; margin: 0.5rem 0; box-shadow: 0 2px 4px rgba(184, 134, 11, 0.2);">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.5rem;">
            <h4 style="margin: 0; color: #B8860B;">{status_icon} {title}</h4>
            <span style="background-color: {status_color}; color: white; padding: 0.2rem 0.5rem; border-radius: 8px; font-size: 0.8rem; text-transform: capitalize;">
                {status}
            </span>
        </div>
        
        <div style="display: flex; justify-content: space-between; align-items: center; font-size: 0.9rem; color: #666;">
            <span>📅 Due: {due_date if due_date else 'No deadline'}</span>
            <span>Project ID: {project_id}</span>
        </div>
        
        <div style="margin-top: 0.5rem; font-size: 0.8rem; color: #888;">
            <strong>Milestone ID:</strong> {milestone_id}
        </div>
    </div>
    """
    
    st.markdown(card_html, unsafe_allow_html=True)

def render_stats_chart(data: List[Dict], chart_type: str = "bar", title: str = "Statistics"):
    """Render a gold-themed chart"""
    if not data:
        st.info("No data available for chart")
        return
    
    if chart_type == "bar":
        fig = px.bar(
            data,
            title=title,
            color_discrete_sequence=['#FFD700', '#FFA500', '#B8860B', '#DAA520']
        )
    elif chart_type == "pie":
        fig = px.pie(
            data,
            title=title,
            color_discrete_sequence=['#FFD700', '#FFA500', '#B8860B', '#DAA520', '#F4A460']
        )
    elif chart_type == "line":
        fig = px.line(
            data,
            title=title,
            color_discrete_sequence=['#B8860B']
        )
    else:
        fig = px.bar(data, title=title)
    
    # Apply gold theme to chart
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        title_font_color='#B8860B',
        title_font_size=18,
        font_family="Arial",
        xaxis_title_font_color='#B8860B',
        yaxis_title_font_color='#B8860B',
        legend_font_color='#B8860B'
    )
    
    st.plotly_chart(fig, use_container_width=True)

def render_info_box(message: str, box_type: str = "info"):
    """Render a gold-themed info box"""
    type_styles = {
        'info': {'bg': '#FFFFE0', 'border': '#B8860B', 'icon': 'ℹ️'},
        'success': {'bg': '#F0FFF0', 'border': '#28a745', 'icon': '✅'},
        'warning': {'bg': '#FFF8DC', 'border': '#ffc107', 'icon': '⚠️'},
        'error': {'bg': '#FFE4E1', 'border': '#dc3545', 'icon': '❌'}
    }
    
    style = type_styles.get(box_type, type_styles['info'])
    
    st.markdown(f"""
    <div style="background-color: {style['bg']}; border: 2px solid {style['border']}; border-radius: 8px; padding: 1rem; margin: 1rem 0;">
        <strong>{style['icon']} {message}</strong>
    </div>
    """, unsafe_allow_html=True)

def render_action_buttons(actions: List[Dict[str, str]], key_prefix: str = "action"):
    """Render gold-themed action buttons"""
    if not actions:
        return
    
    cols = st.columns(len(actions))
    for i, action in enumerate(actions):
        with cols[i]:
            if st.button(
                action.get('label', 'Action'),
                key=f"{key_prefix}_{i}_{action.get('key', i)}",
                help=action.get('help', ''),
                use_container_width=True
            ):
                if 'callback' in action and callable(action['callback']):
                    action['callback']()
                else:
                    st.info(f"Action: {action.get('label', 'Unknown')}")

def render_data_table(data: List[Dict], title: str = "Data Table", show_index: bool = False):
    """Render a styled data table"""
    if not data:
        render_info_box("No data available", "info")
        return
    
    st.markdown(f"### {title}")
    
    # Convert to DataFrame for better display
    import pandas as pd
    df = pd.DataFrame(data)
    
    # Style the dataframe
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=not show_index
    )
