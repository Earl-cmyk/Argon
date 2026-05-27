import tkinter as tk
from tkinter import ttk
import threading
import queue
from process_visualizer import ProcessVisualizer
from cpu_scheduler import CPUScheduler
from memory_manager import MemoryManager
from virtual_memory import VirtualMemory
from storage_scheduler import StorageScheduler


class TaskManager:
    def __init__(self, parent, main_paned):
        self.parent = parent
        self.main_paned = main_paned
        self.is_collapsed = False
        self.sidebar_width = 400

        self.setup_ui()
        self.init_components()

    def setup_ui(self):
        # Create a frame for the toggle button (floating on the left edge of sidebar)
        self.toggle_frame = tk.Frame(self.parent, bg='#3c8c3c', width=35)
        self.toggle_frame.pack(side=tk.LEFT, fill=tk.Y)
        self.toggle_frame.pack_propagate(False)

        # Toggle button (collapse/expand)
        self.toggle_button = tk.Button(self.toggle_frame, text="▶", command=self.toggle_sidebar,
                                       bg='#4c9c4c', fg='white', font=('Arial', 16, 'bold'),
                                       width=3, height=2, relief=tk.RAISED, bd=2)
        self.toggle_button.pack(pady=15)

        # Main content frame (this will be shown/hidden)
        self.content_frame = tk.Frame(self.parent, bg='#2c2c2c')
        self.content_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Title bar
        title_frame = tk.Frame(self.content_frame, bg='#3c3c3c', height=40)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)

        title_label = tk.Label(title_frame, text="📊 SYSTEM TASK MANAGER",
                               bg='#3c3c3c', fg='white', font=('Arial', 12, 'bold'))
        title_label.pack(pady=10)

        # Notebook for sections (scrollable)
        self.notebook_frame = tk.Frame(self.content_frame, bg='#2c2c2c')
        self.notebook_frame.pack(fill=tk.BOTH, expand=True)

        # Create canvas with scrollbar for notebook
        self.canvas = tk.Canvas(self.notebook_frame, bg='#2c2c2c', highlightthickness=0)
        scrollbar = tk.Scrollbar(self.notebook_frame, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg='#2c2c2c')

        self.scrollable_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Bind mouse wheel for scrolling
        self.canvas.bind("<Enter>", self._bound_to_mousewheel)
        self.canvas.bind("<Leave>", self._unbound_to_mousewheel)

        # Create notebook inside scrollable frame
        self.notebook = ttk.Notebook(self.scrollable_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Section frames
        self.process_frame = tk.Frame(self.notebook, bg='#1e1e1e')
        self.cpu_frame = tk.Frame(self.notebook, bg='#1e1e1e')
        self.memory_frame = tk.Frame(self.notebook, bg='#1e1e1e')
        self.virtual_frame = tk.Frame(self.notebook, bg='#1e1e1e')
        self.storage_frame = tk.Frame(self.notebook, bg='#1e1e1e')

        self.notebook.add(self.process_frame, text="🔄 Process States")
        self.notebook.add(self.cpu_frame, text="⚡ CPU Scheduling")
        self.notebook.add(self.memory_frame, text="💾 Memory")
        self.notebook.add(self.virtual_frame, text="📄 Virtual Memory")
        self.notebook.add(self.storage_frame, text="💿 Storage")

    def _bound_to_mousewheel(self, event):
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _unbound_to_mousewheel(self, event):
        self.canvas.unbind_all("<MouseWheel>")

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def init_components(self):
        # Initialize all visualizers
        self.process_visualizer = ProcessVisualizer(self.process_frame)
        self.cpu_scheduler = CPUScheduler(self.cpu_frame, self)
        self.memory_manager = MemoryManager(self.memory_frame)
        self.virtual_memory = VirtualMemory(self.virtual_frame)
        self.storage_scheduler = StorageScheduler(self.storage_frame)

    def toggle_sidebar(self):
        if self.is_collapsed:
            # Expand sidebar
            self.content_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            self.toggle_button.config(text="▶")
            self.is_collapsed = False
            # Adjust sash position
            self.main_paned.sash_place(0, 1000, 0)
        else:
            # Collapse sidebar
            self.content_frame.pack_forget()
            self.toggle_button.config(text="◀")
            self.is_collapsed = True
            # Adjust sash position (collapse to just the toggle button)
            self.main_paned.sash_place(0, self.parent.winfo_width() - 30, 0)

    def on_resize(self):
        # Update layouts when window is resized
        if hasattr(self.process_visualizer, 'update_layout'):
            self.process_visualizer.update_layout()
        if hasattr(self.cpu_scheduler, 'update_layout'):
            self.cpu_scheduler.update_layout()
        if hasattr(self.memory_manager, 'update_layout'):
            self.memory_manager.update_layout()
        if hasattr(self.virtual_memory, 'update_layout'):
            self.virtual_memory.update_layout()
        if hasattr(self.storage_scheduler, 'update_layout'):
            self.storage_scheduler.update_layout()

    def run_python_process(self, file_path):
        # Add to CPU scheduler
        self.cpu_scheduler.add_process(file_path)
        # Update process visualizer
        self.process_visualizer.add_process(file_path)