

import sys
from models import User, Project, Task
from utils import save_data, load_data, find_user_by_name, find_project_by_title, format_date
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()
users = load_data()

def show_help():
    """Display help menu"""
    help_text = """
[bold cyan]📋 COMMANDS:[/bold cyan]

[bold green]USER MANAGEMENT:[/bold green]
  add-user --name "Alex" [--email "alex@email.com"]  - Add new user
  list-users                                          - Show all users
  show-user --name "Alex"                            - Show user details

[bold green]PROJECT MANAGEMENT:[/bold green]
  add-project --user "Alex" --title "CLI Tool" [--description "Desc"] [--due-date 2024-12-31]
  list-projects [--user "Alex"]                       - List projects
  show-project --title "CLI Tool"                     - Show project details

[bold green]TASK MANAGEMENT:[/bold green]
  add-task --project "CLI Tool" --title "Implement" [--assign "Alex"] [--status pending]
  list-tasks --project "CLI Tool"                     - List all tasks
  complete-task --id TASK_ID                          - Mark task complete
  update-task --id TASK_ID --status "in_progress"    - Update task status

[bold green]SYSTEM:[/bold green]
  help                                                - Show this help
  stats                                               - Show statistics
  exit                                                - Save and exit

[dim]Example: add-user --name "John" --email "john@email.com"[/dim]
    """
    console.print(Panel(help_text, title="Help", border_style="cyan"))

def parse_args(args):
    """Parse command line arguments in --key value format"""
    result = {}
    i = 0
    while i < len(args):
        if args[i].startswith('--'):
            key = args[i][2:]  # Remove --
            if i + 1 < len(args) and not args[i + 1].startswith('--'):
                result[key] = args[i + 1]
                i += 2
            else:
                result[key] = True
                i += 1
        else:
            i += 1
    return result

# ===== USER COMMANDS =====

def cmd_add_user(args):
    """Add a new user: add-user --name "Alex" [--email "alex@email.com"]"""
    params = parse_args(args)
    
    if 'name' not in params:
        console.print("[red]✗ Error: --name is required[/red]")
        return
    
    name = params['name']
    email = params.get('email', '')
    
    user = User(name, email)
    users.append(user)
    save_data(users)
    console.print(f"[green]✓ User added: {name} (ID: {user.id[-8:]})[/green]")

def cmd_list_users(args):
    """List all users"""
    if not users:
        console.print("[yellow]No users found[/yellow]")
        return
    
    table = Table(title=f"Users ({len(users)})")
    table.add_column("Name", style="green")
    table.add_column("Email", style="blue")
    table.add_column("Projects", justify="center")
    table.add_column("User ID", style="cyan")
    
    for user in users:
        table.add_row(
            user.name,
            user.email or "-",
            str(len(user.projects)),
            user.id[-8:]
        )
    
    console.print(table)

def cmd_show_user(args):
    """Show user details: show-user --name "Alex" """
    params = parse_args(args)
    
    if 'name' not in params:
        console.print("[red]✗ Error: --name is required[/red]")
        return
    
    user = find_user_by_name(users, params['name'])
    if not user:
        console.print("[red]✗ User not found[/red]")
        return
    
    console.print(f"\n[bold cyan]👤 User: {user.name}[/bold cyan]")
    console.print(f"  Email: {user.email or 'N/A'}")
    console.print(f"  ID: {user.id}")
    console.print(f"  Projects: {len(user.projects)}")
    
    if user.projects:
        proj_table = Table(title="Projects")
        proj_table.add_column("Title", style="green")
        proj_table.add_column("Due Date", style="yellow")
        proj_table.add_column("Tasks", justify="center")
        
        for proj in user.projects:
            proj_table.add_row(
                proj.title,
                format_date(proj.due_date),
                str(len(proj.tasks))
            )
        console.print(proj_table)

# ===== PROJECT COMMANDS =====

def cmd_add_project(args):
    """Add project: add-project --user "Alex" --title "CLI Tool" [--description "Desc"] [--due-date 2024-12-31]"""
    params = parse_args(args)
    
    if 'user' not in params or 'title' not in params:
        console.print("[red]✗ Error: --user and --title are required[/red]")
        return
    
    user = find_user_by_name(users, params['user'])
    if not user:
        console.print("[red]✗ User not found[/red]")
        return
    
    title = params['title']
    description = params.get('description', '')
    due_date = params.get('due-date', None)
    
    project = Project(title, description, due_date)
    user.add_project(project)
    save_data(users)
    console.print(f"[green]✓ Project added to {user.name}: {title} (ID: {project.id[-8:]})[/green]")

def cmd_list_projects(args):
    """List projects: list-projects [--user "Alex"]"""
    params = parse_args(args)
    
    if 'user' in params:
        user = find_user_by_name(users, params['user'])
        if not user:
            console.print("[red]✗ User not found[/red]")
            return
        projects = user.projects
        title = f"Projects for {user.name}"
    else:
        projects = []
        for user in users:
            projects.extend(user.projects)
        title = f"All Projects ({len(projects)})"
    
    if not projects:
        console.print("[yellow]No projects found[/yellow]")
        return
    
    table = Table(title=title)
    table.add_column("Title", style="green")
    table.add_column("Description", style="blue")
    table.add_column("Due Date", style="yellow")
    table.add_column("Tasks", justify="center")
    table.add_column("Owner", style="magenta")
    
    for proj in projects:
        # Find owner
        owner = "Unknown"
        for user in users:
            if proj in user.projects:
                owner = user.name
                break
        
        table.add_row(
            proj.title,
            proj.description[:20] + "..." if len(proj.description) > 20 else proj.description,
            format_date(proj.due_date),
            str(len(proj.tasks)),
            owner
        )
    
    console.print(table)

def cmd_show_project(args):
    """Show project: show-project --title "CLI Tool" """
    params = parse_args(args)
    
    if 'title' not in params:
        console.print("[red]✗ Error: --title is required[/red]")
        return
    
    user, project = find_project_by_title(users, params['title'])
    if not project:
        console.print("[red]✗ Project not found[/red]")
        return
    
    console.print(f"\n[bold cyan]📁 Project: {project.title}[/bold cyan]")
    console.print(f"  Description: {project.description or 'No description'}")
    console.print(f"  Due Date: {format_date(project.due_date)}")
    console.print(f"  Owner: {user.name}")
    console.print(f"  Project ID: {project.id[-8:]}")
    
    if project.tasks:
        task_table = Table(title="Tasks")
        task_table.add_column("Title", style="green")
        task_table.add_column("Assigned To", style="blue")
        task_table.add_column("Status", justify="center")
        
        for task in project.tasks:
            status_color = "green" if task.status == "completed" else "yellow" if task.status == "in_progress" else "red"
            task_table.add_row(
                task.title,
                task.assigned_to or "Unassigned",
                f"[{status_color}]{task.status}[/{status_color}]"
            )
        console.print(task_table)

# ===== TASK COMMANDS =====

def cmd_add_task(args):
    """Add task: add-task --project "CLI Tool" --title "Implement" [--assign "Alex"] [--status pending]"""
    params = parse_args(args)
    
    if 'project' not in params or 'title' not in params:
        console.print("[red]✗ Error: --project and --title are required[/red]")
        return
    
    user, project = find_project_by_title(users, params['project'])
    if not project:
        console.print("[red]✗ Project not found[/red]")
        return
    
    title = params['title']
    assigned_to = params.get('assign', '')
    status = params.get('status', 'pending')
    
    task = Task(title, assigned_to, status)
    project.add_task(task)
    save_data(users)
    console.print(f"[green]✓ Task added to '{project.title}': {title} (ID: {task.id[-8:]})[/green]")

def cmd_list_tasks(args):
    """List tasks: list-tasks --project "CLI Tool" """
    params = parse_args(args)
    
    if 'project' not in params:
        console.print("[red]✗ Error: --project is required[/red]")
        return
    
    user, project = find_project_by_title(users, params['project'])
    if not project:
        console.print("[red]✗ Project not found[/red]")
        return
    
    if not project.tasks:
        console.print("[yellow]No tasks in this project[/yellow]")
        return
    
    table = Table(title=f"Tasks in '{project.title}'")
    table.add_column("ID", style="cyan")
    table.add_column("Title", style="green")
    table.add_column("Assigned To", style="blue")
    table.add_column("Status", justify="center")
    
    for task in project.tasks:
        status_color = "green" if task.status == "completed" else "yellow" if task.status == "in_progress" else "red"
        table.add_row(
            task.id[-8:],
            task.title,
            task.assigned_to or "Unassigned",
            f"[{status_color}]{task.status}[/{status_color}]"
        )
    
    console.print(table)

def cmd_complete_task(args):
    """Complete task: complete-task --id TASK_ID"""
    params = parse_args(args)
    
    if 'id' not in params:
        console.print("[red]✗ Error: --id is required[/red]")
        return
    
    # Find task across all projects
    task_id = params['id']
    for user in users:
        for project in user.projects:
            for task in project.tasks:
                if task.id.endswith(task_id):
                    task.complete()
                    save_data(users)
                    console.print(f"[green]✓ Task completed: {task.title}[/green]")
                    return
    
    console.print("[red]✗ Task not found[/red]")

def cmd_update_task(args):
    """Update task: update-task --id TASK_ID --status "in_progress" """
    params = parse_args(args)
    
    if 'id' not in params or 'status' not in params:
        console.print("[red]✗ Error: --id and --status are required[/red]")
        return
    
    task_id = params['id']
    new_status = params['status']
    
    # Find task across all projects
    for user in users:
        for project in user.projects:
            for task in project.tasks:
                if task.id.endswith(task_id):
                    task.status = new_status
                    save_data(users)
                    console.print(f"[green]✓ Task updated: {task.title} -> {new_status}[/green]")
                    return
    
    console.print("[red]✗ Task not found[/red]")

def cmd_stats(args):
    """Show system statistics"""
    total_users = len(users)
    total_projects = sum(len(u.projects) for u in users)
    total_tasks = sum(sum(len(p.tasks) for p in u.projects) for u in users)
    
    completed_tasks = 0
    in_progress_tasks = 0
    pending_tasks = 0
    
    for user in users:
        for project in user.projects:
            for task in project.tasks:
                if task.status == "completed":
                    completed_tasks += 1
                elif task.status == "in_progress":
                    in_progress_tasks += 1
                else:
                    pending_tasks += 1
    
    stats_panel = Panel.fit(
        f"[bold]System Statistics[/bold]\n\n"
        f"[cyan]Users:[/cyan]     {total_users}\n"
        f"[cyan]Projects:[/cyan]  {total_projects}\n"
        f"[cyan]Tasks:[/cyan]     {total_tasks}\n"
        f"[green]  ✓ Completed:[/green] {completed_tasks}\n"
        f"[yellow]  ○ In Progress:[/yellow] {in_progress_tasks}\n"
        f"[red]  ○ Pending:[/red] {pending_tasks}\n",
        title="📊 Stats",
        border_style="green"
    )
    console.print(stats_panel)

# ===== MAIN LOOP =====

def main():
    """Main entry point"""
    console.print(Panel.fit(
        "[bold blue]Project Management CLI Tool[/bold blue]\n"
        "[cyan]Manage users, projects, and tasks[/cyan]",
        border_style="blue"
    ))
    console.print("[dim]Type 'help' for available commands[/dim]")
    
    while True:
        try:
            cmd_input = input("\n> ").strip()
            if not cmd_input:
                continue
            
            parts = cmd_input.split()
            command = parts[0].lower()
            args = parts[1:]
            
            if command == "exit":
                save_data(users)
                console.print("[blue]Goodbye! 👋[/blue]")
                break
            
            elif command == "help":
                show_help()
            
            elif command == "add-user":
                cmd_add_user(args)
            
            elif command == "list-users":
                cmd_list_users(args)
            
            elif command == "show-user":
                cmd_show_user(args)
            
            elif command == "add-project":
                cmd_add_project(args)
            
            elif command == "list-projects":
                cmd_list_projects(args)
            
            elif command == "show-project":
                cmd_show_project(args)
            
            elif command == "add-task":
                cmd_add_task(args)
            
            elif command == "list-tasks":
                cmd_list_tasks(args)
            
            elif command == "complete-task":
                cmd_complete_task(args)
            
            elif command == "update-task":
                cmd_update_task(args)
            
            elif command == "stats":
                cmd_stats(args)
            
            else:
                console.print(f"[red]Unknown command: {command}[/red]")
                console.print("[dim]Type 'help' for available commands[/dim]")
        
        except KeyboardInterrupt:
            print()
            save_data(users)
            console.print("[blue]Goodbye! 👋[/blue]")
            break
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")

if __name__ == "__main__":
    main()
