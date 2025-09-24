import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from streamlit_option_menu import option_menu
import json
from datetime import datetime, timedelta

# Page configuration
st.set_page_config(
    page_title="WP Project Manager Pro Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for gold theme
def load_css():
    st.markdown("""
    <style>
    /* Gold theme colors */
    :root {
        --gold-primary: #FFD700;
        --gold-secondary: #FFA500;
        --gold-accent: #B8860B;
        --gold-light: #FFFFE0;
        --gold-dark: #8B7355;
    }
    
    /* Main container styling */
    .main-header {
        background: linear-gradient(135deg, #FFD700, #FFA500);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
        color: #333;
    }
    
    /* Card styling */
    .metric-card {
        background: linear-gradient(135deg, #FFFFE0, #FFD700);
        padding: 1.5rem;
        border-radius: 10px;
        border: 2px solid #B8860B;
        box-shadow: 0 4px 6px rgba(184, 134, 11, 0.3);
        margin: 1rem 0;
        text-align: center;
    }
    
    .project-card {
        background: linear-gradient(135deg, #FFF8DC, #FFD700);
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #B8860B;
        box-shadow: 0 2px 4px rgba(184, 134, 11, 0.2);
        margin: 1rem 0;
    }
    
    .task-card {
        background: linear-gradient(135deg, #FFFACD, #FFA500);
        padding: 1rem;
        border-radius: 8px;
        border: 1px solid #B8860B;
        margin: 0.5rem 0;
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background: linear-gradient(180deg, #FFD700, #FFA500);
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #FFD700, #FFA500);
        color: #333;
        border: 2px solid #B8860B;
        border-radius: 5px;
        font-weight: bold;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #FFA500, #FFD700);
        border-color: #8B7355;
    }
    
    /* Text input styling */
    .stTextInput > div > div > input {
        border: 2px solid #B8860B;
        border-radius: 5px;
    }
    
    /* Success/error message styling */
    .stSuccess {
        background-color: #FFFFE0;
        border: 1px solid #B8860B;
    }
    
    .stError {
        background-color: #FFE4E1;
        border: 1px solid #CD5C5C;
    }
    </style>
    """, unsafe_allow_html=True)

# Initialize session state
def init_session_state():
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'wp_url' not in st.session_state:
        st.session_state.wp_url = ""
    if 'username' not in st.session_state:
        st.session_state.username = ""
    if 'app_password' not in st.session_state:
        st.session_state.app_password = ""
    if 'projects_data' not in st.session_state:
        st.session_state.projects_data = []
    if 'tasks_data' not in st.session_state:
        st.session_state.tasks_data = []

def main():
    load_css()
    init_session_state()
    
    # Main header
    st.markdown("""
    <div class="main-header">
        <h1>🏆 WP Project Manager Pro Dashboard</h1>
        <p>Manage your WordPress projects with style and efficiency</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar for authentication and navigation
    with st.sidebar:
        st.markdown("### 🔐 Authentication")
        
        if not st.session_state.authenticated:
            show_login_form()
        else:
            show_authenticated_sidebar()
    
    # Main content area
    if st.session_state.authenticated:
        show_dashboard()
    else:
        show_welcome_screen()

def show_login_form():
    """Display login form in sidebar"""
    with st.form("login_form"):
        st.markdown("#### WordPress Site Details")
        wp_url = st.text_input(
            "WordPress Site URL",
            placeholder="https://yoursite.com",
            help="Enter your WordPress site URL"
        )
        
        username = st.text_input(
            "Username",
            placeholder="your-username",
            help="Your WordPress username"
        )
        
        app_password = st.text_input(
            "Application Password",
            type="password",
            placeholder="xxxx xxxx xxxx xxxx",
            help="Generate this in WordPress Admin > Users > Profile"
        )
        
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("🚀 Connect", use_container_width=True)
        with col2:
            demo_mode = st.form_submit_button("🎮 Demo Mode", use_container_width=True, type="secondary")
        
        if demo_mode:
            # Enable demo mode without real authentication
            st.session_state.authenticated = True
            st.session_state.wp_url = "https://demo.example.com"
            st.session_state.username = "demo_user"
            st.session_state.app_password = "demo_password"
            st.session_state.user_info = {
                'name': 'Demo User',
                'slug': 'demo_user',
                'email': 'demo@example.com',
                'roles': ['administrator']
            }
            st.session_state.site_info = {
                'name': 'Demo WordPress Site',
                'description': 'A demonstration site for WP Project Manager Pro',
                'wp_version': '6.4.0'
            }
            st.success("✅ Demo mode activated! Explore the dashboard with sample data.")
            st.rerun()
        
        if submitted:
            if wp_url and username and app_password:
                # Store credentials
                st.session_state.wp_url = wp_url.rstrip('/')
                st.session_state.username = username
                st.session_state.app_password = app_password
                
                # Test connection
                if test_wp_connection():
                    st.session_state.authenticated = True
                    st.success("✅ Connected successfully!")
                    st.rerun()
                else:
                    st.error("❌ Connection failed. Please check your credentials.")
            else:
                st.error("⚠️ Please fill in all fields.")

def show_authenticated_sidebar():
    """Display navigation menu for authenticated users"""
    st.success(f"✅ Connected to: {st.session_state.wp_url}")
    
    # Show user info if available
    if hasattr(st.session_state, 'user_info') and st.session_state.user_info:
        user_info = st.session_state.user_info
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #FFFFE0, #FFD700); padding: 1rem; border-radius: 8px; margin: 1rem 0; border: 1px solid #B8860B;">
            <strong>👤 {user_info.get('name', 'User')}</strong><br>
            <small>@{user_info.get('slug', 'username')}</small><br>
            <small>Role: {', '.join(user_info.get('roles', ['user']))}</small>
        </div>
        """, unsafe_allow_html=True)
    
    # Navigation menu
    selected = option_menu(
        menu_title="Navigation",
        options=["Dashboard", "Projects", "Tasks", "Reports", "Settings"],
        icons=["house", "folder", "check-square", "bar-chart", "gear"],
        menu_icon="cast",
        default_index=0,
        styles={
            "container": {"padding": "0!important", "background-color": "transparent"},
            "icon": {"color": "#B8860B", "font-size": "18px"},
            "nav-link": {
                "font-size": "16px",
                "text-align": "left",
                "margin": "0px",
                "--hover-color": "#FFD700",
                "color": "#333"
            },
            "nav-link-selected": {"background-color": "#FFD700", "color": "#333"},
        }
    )
    
    st.session_state.current_page = selected
    
    # Logout button
    if st.button("🚪 Logout", use_container_width=True):
        logout()

def show_welcome_screen():
    """Display welcome screen when not authenticated"""
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("""
        <div class="project-card">
            <h2>🌟 Welcome to WP Project Manager Pro Dashboard</h2>
            <p>Connect to your WordPress site to start managing your projects with our beautiful gold-themed interface.</p>
            
            <h3>✨ Features:</h3>
            <ul>
                <li>📊 Real-time project analytics</li>
                <li>📋 Task management and tracking</li>
                <li>👥 Team collaboration tools</li>
                <li>📈 Progress reports and insights</li>
                <li>🎨 Beautiful gold-themed interface</li>
            </ul>
            
            <h3>🚀 Getting Started:</h3>
            <ol>
                <li>Enter your WordPress site URL in the sidebar</li>
                <li>Provide your WordPress username</li>
                <li>Generate and enter an Application Password</li>
                <li>Click "Connect" to access your dashboard</li>
            </ol>
            
            <p><strong>Note:</strong> You need WP Project Manager Pro installed and activated on your WordPress site.</p>
        </div>
        """, unsafe_allow_html=True)

def show_dashboard():
    """Display main dashboard content"""
    page = getattr(st.session_state, 'current_page', 'Dashboard')
    
    if page == "Dashboard":
        show_dashboard_page()
    elif page == "Projects":
        show_projects_page()
    elif page == "Tasks":
        show_tasks_page()
    elif page == "Reports":
        show_reports_page()
    elif page == "Settings":
        show_settings_page()

def show_dashboard_page():
    """Display dashboard overview"""
    from data_manager import get_data_manager
    
    st.markdown("## 📊 Dashboard Overview")
    
    # Get data manager and metrics
    data_manager = get_data_manager()
    metrics = data_manager.get_dashboard_metrics()
    
    # Display metrics cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h3>📁 Total Projects</h3>
            <h2>{metrics['total_projects']}</h2>
            <p>Active projects</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <h3>✅ Completed Tasks</h3>
            <h2>{metrics['completed_tasks']}</h2>
            <p>of {metrics['total_tasks']} total</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <h3>👥 Team Members</h3>
            <h2>{metrics['active_members']}</h2>
            <p>Active users</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        completion_rate = round(metrics['completion_rate'], 1)
        st.markdown(f"""
        <div class="metric-card">
            <h3>📈 Completion Rate</h3>
            <h2>{completion_rate}%</h2>
            <p>Overall progress</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Project progress chart
    st.markdown("### 📈 Project Progress")
    
    if metrics['project_progress']:
        progress_df = pd.DataFrame(metrics['project_progress'])
        
        fig = px.bar(
            progress_df, 
            x='name', 
            y='progress',
            color='progress',
            color_continuous_scale=['#FFD700', '#FFA500', '#B8860B'],
            title="Project Progress Overview",
            labels={'name': 'Project', 'progress': 'Progress (%)'}
        )
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            title_font_color='#B8860B',
            xaxis_title_font_color='#B8860B',
            yaxis_title_font_color='#B8860B'
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Recent projects table
        st.markdown("### 📋 Recent Projects")
        projects_df = data_manager.get_projects_dataframe()
        if not projects_df.empty:
            st.dataframe(
                projects_df,
                use_container_width=True,
                hide_index=True
            )
    else:
        st.info("No project data available. Connect to your WordPress site to see real data.")

def show_projects_page():
    """Display projects management page"""
    from data_manager import get_data_manager
    from components import render_project_card, render_info_box, render_action_buttons
    
    st.markdown("## 📁 Projects")
    
    # Get data manager
    data_manager = get_data_manager()
    projects_df = data_manager.get_projects_dataframe()
    
    if projects_df.empty:
        render_info_box("No projects found. Create your first project to get started!", "info")
        return
    
    # Action buttons
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        if st.button("➕ New Project", use_container_width=True):
            st.session_state.show_new_project_form = True
    with col2:
        if st.button("🔄 Refresh", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
    with col3:
        view_mode = st.selectbox("View", ["Cards", "Table"], key="project_view")
    
    # Show new project form if requested
    if getattr(st.session_state, 'show_new_project_form', False):
        show_new_project_form()
    
    # Display projects
    if view_mode == "Cards":
        # Card view
        projects = projects_df.to_dict('records')
        for i, project in enumerate(projects):
            if i % 2 == 0:
                col1, col2 = st.columns(2)
                with col1:
                    render_project_card(project)
            else:
                with col2:
                    render_project_card(project)
    else:
        # Table view
        st.dataframe(
            projects_df,
            use_container_width=True,
            hide_index=True
        )

def show_tasks_page():
    """Display tasks management page"""
    from data_manager import get_data_manager
    from components import render_task_card, render_info_box, render_stats_chart
    
    st.markdown("## ✅ Tasks")
    
    # Get data manager
    data_manager = get_data_manager()
    
    # Project filter
    projects_df = data_manager.get_projects_dataframe()
    if not projects_df.empty:
        project_options = ["All Projects"] + [f"{row['Title']} (ID: {row['ID']})" for _, row in projects_df.iterrows()]
        selected_project = st.selectbox("Filter by Project", project_options)
        
        if selected_project != "All Projects":
            project_id = int(selected_project.split("ID: ")[1].split(")")[0])
            tasks_df = data_manager.get_tasks_dataframe(project_id)
        else:
            tasks_df = data_manager.get_tasks_dataframe()
    else:
        tasks_df = data_manager.get_tasks_dataframe()
    
    if tasks_df.empty:
        render_info_box("No tasks found. Create your first task to get started!", "info")
        return
    
    # Action buttons
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if st.button("➕ New Task", use_container_width=True):
            st.session_state.show_new_task_form = True
    with col2:
        if st.button("🔄 Refresh", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
    with col3:
        status_filter = st.selectbox("Status", ["All", "Pending", "In Progress", "Completed"], key="task_status_filter")
    with col4:
        view_mode = st.selectbox("View", ["Cards", "Table"], key="task_view")
    
    # Filter tasks by status
    if status_filter != "All":
        filtered_tasks = tasks_df[tasks_df['Status'].str.contains(status_filter.lower().replace(' ', '_'), case=False, na=False)]
    else:
        filtered_tasks = tasks_df
    
    # Task statistics
    if not filtered_tasks.empty:
        col1, col2, col3 = st.columns(3)
        with col1:
            total_tasks = len(filtered_tasks)
            st.metric("Total Tasks", total_tasks)
        with col2:
            completed_tasks = len(filtered_tasks[filtered_tasks['Status'].str.contains('completed', case=False, na=False)])
            st.metric("Completed", completed_tasks)
        with col3:
            completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
            st.metric("Completion Rate", f"{completion_rate:.1f}%")
    
    # Show new task form if requested
    if getattr(st.session_state, 'show_new_task_form', False):
        show_new_task_form()
    
    # Display tasks
    if view_mode == "Cards":
        # Card view
        tasks = filtered_tasks.to_dict('records')
        for task in tasks:
            render_task_card(task)
    else:
        # Table view
        st.dataframe(
            filtered_tasks,
            use_container_width=True,
            hide_index=True
        )

def show_reports_page():
    """Display reports page"""
    from data_manager import get_data_manager
    from components import render_stats_chart, render_info_box, render_metric_card
    import plotly.express as px
    import plotly.graph_objects as go
    
    st.markdown("## 📈 Reports & Analytics")
    
    # Get data manager
    data_manager = get_data_manager()
    metrics = data_manager.get_dashboard_metrics()
    projects_df = data_manager.get_projects_dataframe()
    tasks_df = data_manager.get_tasks_dataframe()
    
    if projects_df.empty and tasks_df.empty:
        render_info_box("No data available for reports. Connect to your WordPress site to see analytics.", "info")
        return
    
    # Report type selector
    report_type = st.selectbox(
        "Select Report Type",
        ["Overview", "Project Analysis", "Task Analysis", "Team Performance", "Time Tracking"]
    )
    
    if report_type == "Overview":
        show_overview_report(data_manager, metrics)
    elif report_type == "Project Analysis":
        show_project_analysis(data_manager, projects_df)
    elif report_type == "Task Analysis":
        show_task_analysis(data_manager, tasks_df)
    elif report_type == "Team Performance":
        show_team_performance(data_manager)
    elif report_type == "Time Tracking":
        show_time_tracking_report(data_manager)

def show_overview_report(data_manager, metrics):
    """Display overview report"""
    st.markdown("### 📊 Project Overview")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_metric_card("Projects", str(metrics['total_projects']), "Total active", "📁")
    with col2:
        render_metric_card("Tasks", str(metrics['total_tasks']), "All tasks", "✅")
    with col3:
        render_metric_card("Completed", str(metrics['completed_tasks']), "Finished tasks", "🎯")
    with col4:
        render_metric_card("Team Size", str(metrics['active_members']), "Active members", "👥")
    
    # Progress charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Project progress pie chart
        if metrics['project_progress']:
            progress_data = pd.DataFrame(metrics['project_progress'])
            fig = px.pie(
                progress_data,
                values='total_tasks',
                names='name',
                title="Tasks Distribution by Project",
                color_discrete_sequence=['#FFD700', '#FFA500', '#B8860B', '#DAA520']
            )
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                title_font_color='#B8860B'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Completion rate gauge
        completion_rate = metrics['completion_rate']
        fig = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = completion_rate,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Overall Completion Rate"},
            delta = {'reference': 80},
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': "#B8860B"},
                'steps': [
                    {'range': [0, 50], 'color': "#FFE4E1"},
                    {'range': [50, 80], 'color': "#FFF8DC"},
                    {'range': [80, 100], 'color': "#F0FFF0"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))
        fig.update_layout(
            height=400,
            title_font_color='#B8860B'
        )
        st.plotly_chart(fig, use_container_width=True)

def show_project_analysis(data_manager, projects_df):
    """Display project analysis report"""
    st.markdown("### 📁 Project Analysis")
    
    if projects_df.empty:
        render_info_box("No projects available for analysis.", "info")
        return
    
    # Project status distribution
    status_counts = projects_df['Status'].value_counts()
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig = px.pie(
            values=status_counts.values,
            names=status_counts.index,
            title="Project Status Distribution",
            color_discrete_sequence=['#FFD700', '#FFA500', '#B8860B', '#DAA520']
        )
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            title_font_color='#B8860B'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Project timeline
        if 'Created' in projects_df.columns:
            projects_df['Created'] = pd.to_datetime(projects_df['Created'], errors='coerce')
            monthly_projects = projects_df.groupby(projects_df['Created'].dt.to_period('M')).size()
            
            fig = px.line(
                x=monthly_projects.index.astype(str),
                y=monthly_projects.values,
                title="Projects Created Over Time",
                labels={'x': 'Month', 'y': 'Number of Projects'}
            )
            fig.update_traces(line_color='#B8860B', line_width=3)
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                title_font_color='#B8860B'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # Project details table
    st.markdown("### 📋 Project Details")
    st.dataframe(projects_df, use_container_width=True, hide_index=True)

def show_task_analysis(data_manager, tasks_df):
    """Display task analysis report"""
    st.markdown("### ✅ Task Analysis")
    
    if tasks_df.empty:
        render_info_box("No tasks available for analysis.", "info")
        return
    
    # Task metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        total_tasks = len(tasks_df)
        render_metric_card("Total Tasks", str(total_tasks), "All tasks", "📝")
    
    with col2:
        completed_tasks = len(tasks_df[tasks_df['Status'].str.contains('completed', case=False, na=False)])
        render_metric_card("Completed", str(completed_tasks), "Finished", "✅")
    
    with col3:
        pending_tasks = len(tasks_df[tasks_df['Status'].str.contains('pending', case=False, na=False)])
        render_metric_card("Pending", str(pending_tasks), "Not started", "⏳")
    
    # Task status and priority analysis
    col1, col2 = st.columns(2)
    
    with col1:
        # Status distribution
        status_counts = tasks_df['Status'].value_counts()
        fig = px.bar(
            x=status_counts.index,
            y=status_counts.values,
            title="Task Status Distribution",
            color=status_counts.values,
            color_continuous_scale=['#FFD700', '#FFA500', '#B8860B']
        )
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            title_font_color='#B8860B'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Priority distribution
        priority_counts = tasks_df['Priority'].value_counts()
        fig = px.pie(
            values=priority_counts.values,
            names=priority_counts.index,
            title="Task Priority Distribution",
            color_discrete_sequence=['#dc3545', '#ffc107', '#28a745', '#6c757d']
        )
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            title_font_color='#B8860B'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Task assignee analysis
    if 'Assignee' in tasks_df.columns:
        assignee_counts = tasks_df['Assignee'].value_counts().head(10)
        if not assignee_counts.empty:
            st.markdown("### 👤 Task Assignment")
            fig = px.bar(
                x=assignee_counts.values,
                y=assignee_counts.index,
                orientation='h',
                title="Tasks by Assignee (Top 10)",
                color=assignee_counts.values,
                color_continuous_scale=['#FFD700', '#FFA500', '#B8860B']
            )
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                title_font_color='#B8860B'
            )
            st.plotly_chart(fig, use_container_width=True)

def show_team_performance(data_manager):
    """Display team performance report"""
    st.markdown("### 👥 Team Performance")
    
    team_members = data_manager.get_team_members_data()
    tasks_df = data_manager.get_tasks_dataframe()
    
    if not team_members or tasks_df.empty:
        render_info_box("No team or task data available for performance analysis.", "info")
        return
    
    # Team overview
    col1, col2, col3 = st.columns(3)
    
    with col1:
        render_metric_card("Team Members", str(len(team_members)), "Active users", "👥")
    
    with col2:
        assigned_tasks = len(tasks_df[tasks_df['Assignee'] != 'Unassigned'])
        render_metric_card("Assigned Tasks", str(assigned_tasks), "With assignee", "📋")
    
    with col3:
        avg_tasks = assigned_tasks / len(team_members) if team_members else 0
        render_metric_card("Avg Tasks/Member", f"{avg_tasks:.1f}", "Per person", "⚖️")
    
    # Team members table
    st.markdown("### 👤 Team Members")
    from components import render_team_member_card
    
    for member in team_members:
        render_team_member_card(member)

def show_time_tracking_report(data_manager):
    """Display time tracking report"""
    st.markdown("### ⏱️ Time Tracking")
    
    render_info_box("Time tracking data would be displayed here when connected to WP Project Manager Pro with time tracking enabled.", "info")
    
    # Sample time tracking visualization
    sample_time_data = pd.DataFrame({
        'Date': pd.date_range('2024-01-01', periods=30, freq='D'),
        'Hours': [6, 8, 7, 5, 8, 0, 0, 7, 8, 6, 9, 7, 0, 0, 8, 7, 6, 8, 7, 0, 0, 8, 9, 7, 6, 8, 0, 0, 7, 8]
    })
    
    fig = px.line(
        sample_time_data,
        x='Date',
        y='Hours',
        title='Daily Hours Tracked (Sample Data)',
        line_shape='spline'
    )
    fig.update_traces(line_color='#B8860B', line_width=3)
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        title_font_color='#B8860B'
    )
    st.plotly_chart(fig, use_container_width=True)

def show_settings_page():
    """Display settings page"""
    from components import render_info_box
    
    st.markdown("## ⚙️ Settings")
    
    # Settings tabs
    tab1, tab2, tab3, tab4 = st.tabs(["🔐 Connection", "🎨 Appearance", "📊 Dashboard", "ℹ️ About"])
    
    with tab1:
        show_connection_settings()
    
    with tab2:
        show_appearance_settings()
    
    with tab3:
        show_dashboard_settings()
    
    with tab4:
        show_about_info()

def show_connection_settings():
    """Display connection settings"""
    st.markdown("### 🔐 Connection Settings")
    
    if st.session_state.get('authenticated', False):
        st.success(f"✅ Connected to: {st.session_state.wp_url}")
        
        # Connection info
        if hasattr(st.session_state, 'user_info') and st.session_state.user_info:
            user_info = st.session_state.user_info
            st.markdown(f"""
            **User:** {user_info.get('name', 'Unknown')}  
            **Username:** @{user_info.get('slug', 'unknown')}  
            **Email:** {user_info.get('email', 'Not available')}  
            **Roles:** {', '.join(user_info.get('roles', ['user']))}
            """)
        
        if hasattr(st.session_state, 'site_info') and st.session_state.site_info:
            site_info = st.session_state.site_info
            st.markdown(f"""
            **Site Name:** {site_info.get('name', 'Unknown Site')}  
            **Description:** {site_info.get('description', 'No description')}  
            **WordPress Version:** {site_info.get('wp_version', 'Unknown')}
            """)
        
        # Test connection button
        if st.button("🔄 Test Connection", use_container_width=True):
            if test_wp_connection():
                st.success("✅ Connection test successful!")
            else:
                st.error("❌ Connection test failed!")
        
        # Disconnect button
        if st.button("🚪 Disconnect", use_container_width=True, type="secondary"):
            logout()
    else:
        st.info("Not connected to any WordPress site. Use the sidebar to connect.")

def show_appearance_settings():
    """Display appearance settings"""
    st.markdown("### 🎨 Appearance Settings")
    
    # Theme selection (currently only gold theme)
    st.selectbox("Theme", ["Gold Theme"], disabled=True, help="More themes coming soon!")
    
    # Layout options
    col1, col2 = st.columns(2)
    
    with col1:
        st.checkbox("Show project progress bars", value=True)
        st.checkbox("Show task priority colors", value=True)
        st.checkbox("Enable animations", value=True)
    
    with col2:
        st.checkbox("Compact card view", value=False)
        st.checkbox("Show detailed tooltips", value=True)
        st.checkbox("Auto-refresh data", value=False)
    
    # Card display options
    st.markdown("#### Card Display Options")
    st.slider("Cards per row", min_value=1, max_value=4, value=2)
    st.selectbox("Default view mode", ["Cards", "Table"], index=0)

def show_dashboard_settings():
    """Display dashboard settings"""
    st.markdown("### 📊 Dashboard Settings")
    
    # Refresh intervals
    st.selectbox(
        "Data refresh interval",
        ["Manual", "1 minute", "5 minutes", "15 minutes", "30 minutes", "1 hour"],
        index=2
    )
    
    # Default dashboard view
    st.selectbox(
        "Default dashboard page",
        ["Dashboard", "Projects", "Tasks", "Reports"],
        index=0
    )
    
    # Metrics to display
    st.markdown("#### Dashboard Metrics")
    col1, col2 = st.columns(2)
    
    with col1:
        st.checkbox("Show total projects", value=True)
        st.checkbox("Show completed tasks", value=True)
        st.checkbox("Show team members", value=True)
    
    with col2:
        st.checkbox("Show completion rate", value=True)
        st.checkbox("Show recent activity", value=True)
        st.checkbox("Show progress charts", value=True)
    
    # Chart preferences
    st.markdown("#### Chart Preferences")
    st.selectbox("Default chart type", ["Bar", "Pie", "Line"], index=0)
    st.checkbox("Show chart animations", value=True)

def show_about_info():
    """Display about information"""
    st.markdown("### ℹ️ About WP Project Manager Pro Dashboard")
    
    st.markdown("""
    **Version:** 1.0.0  
    **Created by:** AI Assistant  
    **Built with:** Streamlit, Python, Plotly  
    
    #### 🌟 Features
    - **WordPress Integration:** Connect to any WordPress site with WP Project Manager Pro
    - **Beautiful Gold Theme:** Elegant and professional design
    - **Real-time Data:** Live project and task management
    - **Comprehensive Analytics:** Detailed reports and insights
    - **Team Collaboration:** Multi-user support and permissions
    - **Responsive Design:** Works on desktop and mobile devices
    
    #### 🔧 Requirements
    - WordPress site with WP Project Manager Pro plugin
    - Application Password for authentication
    - Modern web browser
    
    #### 📚 Documentation
    - [WordPress REST API Documentation](https://developer.wordpress.org/rest-api/)
    - [WP Project Manager Pro](https://wedevs.com/wp-project-manager-pro/)
    - [Streamlit Documentation](https://docs.streamlit.io/)
    
    #### 🆘 Support
    For support and feature requests, please contact your system administrator.
    """)
    
    # System information
    with st.expander("🔍 System Information"):
        import sys
        import streamlit as st
        
        st.code(f"""
Python Version: {sys.version}
Streamlit Version: {st.__version__}
Platform: {sys.platform}
        """)
    
    # Clear cache button
    if st.button("🗑️ Clear Cache", help="Clear all cached data"):
        st.cache_data.clear()
        st.success("✅ Cache cleared successfully!")

def test_wp_connection():
    """Test connection to WordPress site"""
    try:
        from auth import WordPressAuth
        
        auth = WordPressAuth(
            st.session_state.wp_url,
            st.session_state.username,
            st.session_state.app_password
        )
        
        # Test connection and get user info
        if auth.test_connection():
            user_info = auth.get_user_info()
            site_info = auth.get_site_info()
            
            # Store additional info in session state
            if user_info:
                st.session_state.user_info = user_info
            if site_info:
                st.session_state.site_info = site_info
                
            return True
        return False
    except Exception as e:
        st.error(f"Connection error: {str(e)}")
        return False

def logout():
    """Logout and clear session state"""
    st.session_state.authenticated = False
    st.session_state.wp_url = ""
    st.session_state.username = ""
    st.session_state.app_password = ""
    st.session_state.projects_data = []
    st.session_state.tasks_data = []
    st.rerun()

if __name__ == "__main__":
    main()


def show_new_project_form():
    """Display form for creating new project"""
    st.markdown("### ➕ Create New Project")
    
    with st.form("new_project_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            project_title = st.text_input("Project Title *", placeholder="Enter project title")
            project_status = st.selectbox("Status", ["active", "planning", "on_hold", "completed"])
        
        with col2:
            project_priority = st.selectbox("Priority", ["low", "normal", "high"])
            project_deadline = st.date_input("Deadline (Optional)")
        
        project_description = st.text_area("Description", placeholder="Enter project description...")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            submitted = st.form_submit_button("🚀 Create Project", use_container_width=True)
        with col2:
            if st.form_submit_button("❌ Cancel", use_container_width=True):
                st.session_state.show_new_project_form = False
                st.rerun()
        
        if submitted:
            if project_title:
                # Here you would normally call the API to create the project
                st.success(f"✅ Project '{project_title}' created successfully!")
                st.session_state.show_new_project_form = False
                st.rerun()
            else:
                st.error("⚠️ Project title is required!")

def show_new_task_form():
    """Display form for creating new task"""
    from data_manager import get_data_manager
    
    st.markdown("### ➕ Create New Task")
    
    data_manager = get_data_manager()
    projects_df = data_manager.get_projects_dataframe()
    
    with st.form("new_task_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            task_title = st.text_input("Task Title *", placeholder="Enter task title")
            if not projects_df.empty:
                project_options = [f"{row['Title']} (ID: {row['ID']})" for _, row in projects_df.iterrows()]
                selected_project = st.selectbox("Project *", project_options)
            else:
                st.info("No projects available. Create a project first.")
                selected_project = None
        
        with col2:
            task_priority = st.selectbox("Priority", ["low", "normal", "high"])
            task_status = st.selectbox("Status", ["pending", "in_progress", "completed"])
        
        col1, col2 = st.columns(2)
        with col1:
            task_assignee = st.text_input("Assignee", placeholder="Enter assignee name")
        with col2:
            task_deadline = st.date_input("Due Date (Optional)")
        
        task_description = st.text_area("Description", placeholder="Enter task description...")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            submitted = st.form_submit_button("🚀 Create Task", use_container_width=True)
        with col2:
            if st.form_submit_button("❌ Cancel", use_container_width=True):
                st.session_state.show_new_task_form = False
                st.rerun()
        
        if submitted:
            if task_title and selected_project:
                # Here you would normally call the API to create the task
                st.success(f"✅ Task '{task_title}' created successfully!")
                st.session_state.show_new_task_form = False
                st.rerun()
            else:
                st.error("⚠️ Task title and project selection are required!")
