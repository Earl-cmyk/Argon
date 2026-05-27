import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

# Add the current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from file_manager import FileManager
from task_manager import TaskManager


class MainApplication:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Advanced File Explorer with Task Manager")

        # Get screen dimensions
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()

        # Set window size to 70% of screen (or fixed size if screen is small)
        if screen_width >= 1920:
            window_width = 1200
            window_height = 700
        elif screen_width >= 1366:
            window_width = 1000
            window_height = 600
        else:
            window_width = 800
            window_height = 500

        # Center the window on screen
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2

        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
        self.root.minsize(800, 500)  # Set minimum window size
        self.root.configure(bg='#1e1e1e')

        # Set style
        self.setup_styles()

        # Create main container with PanedWindow for resizable sections
        self.main_paned = tk.PanedWindow(self.root, orient=tk.HORIZONTAL,
                                         bg='#1e1e1e', sashrelief=tk.RAISED,
                                         sashwidth=5, sashpad=2)
        self.main_paned.pack(fill=tk.BOTH, expand=True)

        # Create frame for file manager (left side) - 70% of width
        self.file_manager_frame = tk.Frame(self.main_paned, bg='#1e1e1e')
        self.main_paned.add(self.file_manager_frame, width=int(window_width * 0.7))

        # Create frame for task manager sidebar (right side) - 30% of width
        self.task_manager_frame = tk.Frame(self.main_paned, bg='#2c2c2c',
                                           width=int(window_width * 0.3))
        self.main_paned.add(self.task_manager_frame, width=int(window_width * 0.3))

        # Initialize components
        self.task_manager = TaskManager(self.task_manager_frame, self.main_paned)
        self.file_manager = FileManager(self.file_manager_frame, self.task_manager)

        # Menu bar
        self.create_menu()

        # Status bar
        self.status_bar = tk.Label(self.root, text="Ready | Click ▶ to expand Task Manager",
                                   bd=1, relief=tk.SUNKEN, anchor=tk.W,
                                   bg='#2c2c2c', fg='#00ff00', font=('Arial', 9))
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

        # Bind resize event to update task manager layout
        self.root.bind('<Configure>', self.on_window_resize)

        # Bind keyboard shortcuts
        self.bind_shortcuts()

        # Store current dimensions
        self.current_width = window_width
        self.current_height = window_height

    def bind_shortcuts(self):
        """Bind keyboard shortcuts"""
        self.root.bind('<F12>', lambda e: self.toggle_task_manager())
        self.root.bind('<F5>', lambda e: self.file_manager.refresh_view())
        self.root.bind('<Control-n>', lambda e: self.file_manager.create_file())
        self.root.bind('<Control-Shift-N>', lambda e: self.file_manager.create_folder())
        self.root.bind('<Delete>', lambda e: self.file_manager.delete_item())
        self.root.bind('<Control-f>', lambda e: self.file_manager.search_entry.focus())
        self.root.bind('<Alt-Left>', lambda e: self.file_manager.go_back())
        self.root.bind('<Alt-Right>', lambda e: self.file_manager.go_forward())
        self.root.bind('<Alt-Up>', lambda e: self.file_manager.go_up())

    def setup_styles(self):
        # Configure ttk styles for better visibility
        style = ttk.Style()
        style.theme_use('clam')

        # Notebook styling
        style.configure('TNotebook', background='#1e1e1e', foreground='white', tabmargins=[2, 2, 2, 2])
        style.configure('TNotebook.Tab', background='#2c2c2c', foreground='white',
                        padding=[8, 3], font=('Arial', 9))
        style.map('TNotebook.Tab',
                  background=[('selected', '#3c8c3c')],
                  foreground=[('selected', 'white')])

        # Treeview styling
        style.configure('Treeview', background='#2d2d2d', foreground='white',
                        fieldbackground='#2d2d2d', font=('Arial', 9), rowheight=25)
        style.configure('Treeview.Heading', background='#3c3c3c', foreground='white',
                        font=('Arial', 9, 'bold'))
        style.map('Treeview.Heading', background=[('active', '#4c4c4c')])

        # Button styling
        style.configure('TButton', background='#3c3c3c', foreground='white', padding=5)
        style.map('TButton', background=[('active', '#4c4c4c')])

        # Label styling
        style.configure('TLabel', background='#1e1e1e', foreground='white')

        # Frame styling
        style.configure('TFrame', background='#1e1e1e')

    def on_window_resize(self, event):
        # Only update if window size actually changed significantly
        if event.widget == self.root:
            new_width = event.width
            new_height = event.height

            # Check if size changed by more than 10 pixels
            if abs(new_width - self.current_width) > 10 or abs(new_height - self.current_height) > 10:
                self.current_width = new_width
                self.current_height = new_height

                # Update task manager components when window is resized
                if hasattr(self.task_manager, 'on_resize'):
                    self.task_manager.on_resize()

    def create_menu(self):
        menubar = tk.Menu(self.root, bg='#2c2c2c', fg='white', tearoff=0)
        self.root.config(menu=menubar)

        # File menu
        file_menu = tk.Menu(menubar, tearoff=0, bg='#2c2c2c', fg='white')
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="📄 New File (Ctrl+N)", command=self.file_manager.create_file)
        file_menu.add_command(label="📁 New Folder (Ctrl+Shift+N)", command=self.file_manager.create_folder)
        file_menu.add_separator()
        file_menu.add_command(label="🚪 Exit", command=self.root.quit)

        # View menu
        view_menu = tk.Menu(menubar, tearoff=0, bg='#2c2c2c', fg='white')
        menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_command(label="📋 List View", command=lambda: self.file_manager.change_layout("list"))
        view_menu.add_command(label="🔲 Grid View", command=lambda: self.file_manager.change_layout("grid"))
        view_menu.add_command(label="📊 Detailed View", command=lambda: self.file_manager.change_layout("detailed"))
        view_menu.add_separator()
        view_menu.add_command(label="🔄 Refresh (F5)", command=self.file_manager.refresh_view)
        view_menu.add_separator()
        view_menu.add_command(label="📌 Toggle Task Manager (F12)", command=self.toggle_task_manager)
        view_menu.add_command(label="💻 Toggle CLI (~)", command=self.file_manager.toggle_cli)

        # Window menu
        window_menu = tk.Menu(menubar, tearoff=0, bg='#2c2c2c', fg='white')
        menubar.add_cascade(label="Window", menu=window_menu)
        window_menu.add_command(label="Default Size (1000x600)", command=self.reset_window_size)
        window_menu.add_command(label="Compact Mode (800x500)", command=self.set_compact_mode)
        window_menu.add_command(label="Comfortable Mode (1200x700)", command=self.set_comfortable_mode)

        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0, bg='#2c2c2c', fg='white')
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="📖 About", command=self.show_about)
        help_menu.add_command(label="⌨️ Keyboard Shortcuts", command=self.show_shortcuts)

    def reset_window_size(self):
        """Reset to default window size"""
        self.root.geometry("1000x600")
        self.root.update_idletasks()

        # Center the window
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - 1000) // 2
        y = (screen_height - 600) // 2
        self.root.geometry(f"1000x600+{x}+{y}")

        # Reset sash position
        self.main_paned.sash_place(0, 700, 0)

        self.status_bar.config(text="Ready | Window size reset to default")

    def set_compact_mode(self):
        """Set compact window size for smaller screens"""
        self.root.geometry("800x500")
        self.root.update_idletasks()

        # Center the window
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - 800) // 2
        y = (screen_height - 500) // 2
        self.root.geometry(f"800x500+{x}+{y}")

        # Adjust sash position
        sash_pos = int(800 * 0.7)
        self.main_paned.sash_place(0, sash_pos, 0)

        self.status_bar.config(text="Ready | Compact mode enabled (800x500)")

    def set_comfortable_mode(self):
        """Set comfortable window size for larger screens"""
        self.root.geometry("1200x700")
        self.root.update_idletasks()

        # Center the window
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - 1200) // 2
        y = (screen_height - 700) // 2
        self.root.geometry(f"1200x700+{x}+{y}")

        # Adjust sash position
        sash_pos = int(1200 * 0.7)
        self.main_paned.sash_place(0, sash_pos, 0)

        self.status_bar.config(text="Ready | Comfortable mode enabled (1200x700)")

    def toggle_task_manager(self):
        """Toggle task manager sidebar visibility"""
        current_width = self.main_paned.sash_coord(0)[0] if self.main_paned.sash_coord(0) else 700
        window_width = self.root.winfo_width()

        if current_width > window_width - 100:  # Task manager is collapsed
            new_sash = int(window_width * 0.7)
            self.main_paned.sash_place(0, new_sash, 0)
            self.status_bar.config(text="Ready | Task Manager expanded")
        else:  # Task manager is expanded
            self.main_paned.sash_place(0, window_width - 50, 0)
            self.status_bar.config(text="Ready | Task Manager collapsed - click ▶ to expand")

    def show_shortcuts(self):
        shortcuts_text = """⌨️ Keyboard Shortcuts:

Window Management:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
F12          - Toggle Task Manager
~            - Toggle CLI Terminal (coming soon)

File Operations:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Ctrl+N       - New File
Ctrl+Shift+N - New Folder
Delete       - Delete selected item
F5           - Refresh view
Ctrl+F       - Search files

Navigation:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Alt+Left     - Go Back
Alt+Right    - Go Forward
Alt+Up       - Go Up

Window Modes:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Window Menu  - Switch between:
             • Compact (800x500)
             • Default (1000x600)  
             • Comfortable (1200x700)

Pro Tips:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• Drag the divider between panels to resize
• Click ▶ on task manager to collapse/expand
• Double-click Python files to run them
• Use the CLI for additional commands"""

        messagebox.showinfo("Keyboard Shortcuts", shortcuts_text)

    def show_about(self):
        about_text = """🔧 Advanced File Explorer with Task Manager

Version: 2.0
Developer: Advanced Systems

✨ Features:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📁 File Explorer
   • Navigate, create, delete, edit files
   • Multiple view modes (List, Grid, Detailed)
   • Search and sort functionality
   • Embedded CLI terminal

⚙️ System Task Manager
   • Process State Visualizer with animations
   • CPU Scheduling (FCFS, SJF, Priority, RR)
   • Memory Management with allocation algorithms
   • Virtual Memory with page replacement
   • Disk Scheduling algorithms

🎨 Interface
   • Collapsible sidebar
   • Resizable panels
   • Dark theme for reduced eye strain
   • Keyboard shortcuts support
   • Multiple window sizes

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Built with Python, Tkinter, and SQLite

© 2024 - All Rights Reserved"""

        messagebox.showinfo("About Advanced File Explorer", about_text)

    def run(self):
        """Start the main application loop"""
        self.root.mainloop()


if __name__ == "__main__":
    app = MainApplication()
    app.run()