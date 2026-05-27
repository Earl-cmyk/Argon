import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import os
import shutil
from pathlib import Path
import subprocess
import threading
from datetime import datetime
from database import Database

class FileManager:
    def __init__(self, parent, task_manager=None):
        self.parent = parent
        self.task_manager = task_manager
        self.db = Database()
        self.current_path = os.path.expanduser("~")
        self.view_mode = "list"  # list, grid, detailed
        self.cli_visible = False

        self.setup_ui()
        self.refresh_view()

    def setup_ui(self):
        # Top Navigation Bar
        self.nav_frame = tk.Frame(self.parent, bg='#2c2c2c', height=50)
        self.nav_frame.pack(fill=tk.X, padx=2, pady=2)

        # Back button
        self.back_btn = tk.Button(self.nav_frame, text="←", command=self.go_back,
                                  bg='#3c3c3c', fg='white', font=('Arial', 12))
        self.back_btn.pack(side=tk.LEFT, padx=5)

        # Forward button
        self.forward_btn = tk.Button(self.nav_frame, text="→", command=self.go_forward,
                                     bg='#3c3c3c', fg='white', font=('Arial', 12))
        self.forward_btn.pack(side=tk.LEFT, padx=2)

        # Up button
        self.up_btn = tk.Button(self.nav_frame, text="↑", command=self.go_up,
                                bg='#3c3c3c', fg='white', font=('Arial', 12))
        self.up_btn.pack(side=tk.LEFT, padx=2)

        # Path entry
        self.path_var = tk.StringVar()
        self.path_entry = tk.Entry(self.nav_frame, textvariable=self.path_var,
                                   bg='#3c3c3c', fg='white', insertbackground='white')
        self.path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        self.path_entry.bind('<Return>', self.navigate_to_path)

        # Search bar
        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(self.nav_frame, textvariable=self.search_var,
                                     bg='#3c3c3c', fg='white', width=20)
        self.search_entry.pack(side=tk.RIGHT, padx=5)
        self.search_entry.bind('<KeyRelease>', self.search_files)

        search_label = tk.Label(self.nav_frame, text="🔍", bg='#2c2c2c', fg='white')
        search_label.pack(side=tk.RIGHT)

        # Button bar
        self.button_frame = tk.Frame(self.parent, bg='#2c2c2c', height=40)
        self.button_frame.pack(fill=tk.X, padx=2, pady=2)

        buttons = [
            ("New File", self.create_file),
            ("New Folder", self.create_folder),
            ("Delete", self.delete_item),
            ("Edit", self.edit_file),
            ("List View", lambda: self.change_layout("list")),
            ("Grid View", lambda: self.change_layout("grid")),
            ("Detailed", lambda: self.change_layout("detailed")),
            ("Sort", self.show_sort_menu),
        ]

        for text, command in buttons:
            btn = tk.Button(self.button_frame, text=text, command=command,
                            bg='#3c3c3c', fg='white', padx=10)
            btn.pack(side=tk.LEFT, padx=2)

        # Main content area (File Explorer Panel)
        self.content_frame = tk.Frame(self.parent, bg='#1e1e1e')
        self.content_frame.pack(fill=tk.BOTH, expand=True)

        # Tree view for folder navigation
        self.tree_frame = tk.Frame(self.content_frame, width=200, bg='#252526')
        self.tree_frame.pack(side=tk.LEFT, fill=tk.Y, padx=1)

        self.tree = ttk.Treeview(self.tree_frame, show='tree')
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.tree.bind('<<TreeviewSelect>>', self.on_tree_select)

        # File display area
        self.display_frame = tk.Frame(self.content_frame, bg='#1e1e1e')
        self.display_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Scrollable canvas for grid/list view
        self.canvas = tk.Canvas(self.display_frame, bg='#1e1e1e', highlightthickness=0)
        scrollbar = tk.Scrollbar(self.display_frame, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg='#1e1e1e')

        self.scrollable_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Bottom CLI Console (collapsed by default)
        self.cli_frame = tk.Frame(self.parent, bg='#1e1e1e', height=150)
        self.cli_frame.pack(fill=tk.X, side=tk.BOTTOM)
        self.cli_frame.pack_forget()  # Hidden by default

        self.cli_text = tk.Text(self.cli_frame, bg='#0a0a0a', fg='#00ff00',
                                insertbackground='white', font=('Consolas', 10))
        self.cli_text.pack(fill=tk.BOTH, expand=True)

        self.cli_entry = tk.Entry(self.cli_frame, bg='#0a0a0a', fg='#00ff00',
                                  insertbackground='white', font=('Consolas', 10))
        self.cli_entry.pack(fill=tk.X)
        self.cli_entry.bind('<Return>', self.execute_cli_command)

        # CLI toggle button
        self.cli_toggle = tk.Button(self.button_frame, text="▲ CLI", command=self.toggle_cli,
                                    bg='#3c3c3c', fg='white')
        self.cli_toggle.pack(side=tk.RIGHT, padx=2)

        # Build folder tree
        self.build_folder_tree()

    def toggle_cli(self):
        if self.cli_visible:
            self.cli_frame.pack_forget()
            self.cli_toggle.config(text="▼ CLI")
            self.cli_visible = False
        else:
            self.cli_frame.pack(fill=tk.X, side=tk.BOTTOM)
            self.cli_toggle.config(text="▲ CLI")
            self.cli_visible = True

    def execute_cli_command(self, event=None):
        command = self.cli_entry.get()
        if not command:
            return

        self.cli_text.insert(tk.END, f"\n$ {command}\n")
        self.cli_entry.delete(0, tk.END)

        # Run command in thread
        thread = threading.Thread(target=self.run_cli_command, args=(command,))
        thread.daemon = True
        thread.start()

    def run_cli_command(self, command):
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=10)
            output = result.stdout + result.stderr
            self.parent.after(0, lambda: self.cli_text.insert(tk.END, output))
        except subprocess.TimeoutExpired:
            self.parent.after(0, lambda: self.cli_text.insert(tk.END, "\nCommand timed out\n"))
        except Exception as e:
            self.parent.after(0, lambda: self.cli_text.insert(tk.END, f"\nError: {e}\n"))

    def build_folder_tree(self):
        self.tree.delete(*self.tree.get_children())
        root_node = self.tree.insert("", "end", text="Computer", open=True)
        self.populate_tree(root_node, os.path.expanduser("~"))

    def populate_tree(self, parent, path):
        try:
            for item in os.listdir(path):
                item_path = os.path.join(path, item)
                if os.path.isdir(item_path):
                    node = self.tree.insert(parent, "end", text=item, open=False)
                    self.tree.insert(node, "end", text="dummy")  # Dummy for lazy loading
        except PermissionError:
            pass

    def on_tree_select(self, event):
        selection = self.tree.selection()
        if selection:
            item = selection[0]
            path = self.get_tree_path(item)
            if path and os.path.exists(path):
                self.current_path = path
                self.path_var.set(path)
                self.refresh_view()

    def get_tree_path(self, item):
        path_parts = []
        while item:
            text = self.tree.item(item)['text']
            path_parts.insert(0, text)
            item = self.tree.parent(item)

        if path_parts[0] == "Computer":
            path_parts.pop(0)

        if not path_parts:
            return os.path.expanduser("~")

        path = os.path.join(*path_parts)
        if not os.path.isabs(path):
            path = os.path.join(os.path.expanduser("~"), path)
        return path

    def refresh_view(self):
        # Clear current view
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        try:
            items = os.listdir(self.current_path)
            items.sort()

            if self.view_mode == "list":
                self.show_list_view(items)
            elif self.view_mode == "grid":
                self.show_grid_view(items)
            elif self.view_mode == "detailed":
                self.show_detailed_view(items)

            self.path_var.set(self.current_path)

            # Update database with current files
            self.update_database()
        except PermissionError:
            messagebox.showerror("Error", "Permission denied")

    def show_list_view(self, items):
        row = 0
        for item in items:
            item_path = os.path.join(self.current_path, item)
            is_dir = os.path.isdir(item_path)

            frame = tk.Frame(self.scrollable_frame, bg='#2d2d2d', relief=tk.RAISED, bd=1)
            frame.grid(row=row, column=0, sticky='ew', padx=2, pady=1)

            icon = "📁" if is_dir else "📄"
            label = tk.Label(frame, text=f"{icon} {item}", bg='#2d2d2d', fg='white',
                             anchor='w', cursor='hand2')
            label.pack(fill=tk.X, padx=5, pady=5)

            # Bind events
            label.bind('<Button-1>', lambda e, p=item_path, d=is_dir: self.open_item(p, d))
            label.bind('<Button-3>', lambda e, p=item_path: self.show_context_menu(e, p))

            row += 1

    def show_grid_view(self, items):
        cols = 6
        for i, item in enumerate(items):
            item_path = os.path.join(self.current_path, item)
            is_dir = os.path.isdir(item_path)

            row = i // cols
            col = i % cols

            frame = tk.Frame(self.scrollable_frame, bg='#2d2d2d', relief=tk.RAISED, bd=1,
                             width=100, height=100)
            frame.grid(row=row, column=col, padx=5, pady=5, sticky='n')
            frame.grid_propagate(False)

            icon = "📁" if is_dir else "📄"
            label = tk.Label(frame, text=f"{icon}\n{item[:15]}", bg='#2d2d2d', fg='white',
                             justify='center', cursor='hand2')
            label.pack(expand=True)

            label.bind('<Button-1>', lambda e, p=item_path, d=is_dir: self.open_item(p, d))
            label.bind('<Button-3>', lambda e, p=item_path: self.show_context_menu(e, p))

    def show_detailed_view(self, items):
        # Headers
        headers = ["Name", "Size", "Modified", "Type"]
        for col, header in enumerate(headers):
            header_label = tk.Label(self.scrollable_frame, text=header, bg='#3c3c3c', fg='white',
                                    font=('Arial', 10, 'bold'))
            header_label.grid(row=0, column=col, sticky='ew', padx=1)

        for row, item in enumerate(items, 1):
            item_path = os.path.join(self.current_path, item)
            is_dir = os.path.isdir(item_path)

            try:
                stat = os.stat(item_path)
                size = os.path.getsize(item_path) if not is_dir else "—"
                modified = datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M')
                file_type = "Folder" if is_dir else os.path.splitext(item)[1] or "File"

                name_label = tk.Label(self.scrollable_frame, text=f"{'📁' if is_dir else '📄'} {item}",
                                      bg='#2d2d2d', fg='white', cursor='hand2')
                name_label.grid(row=row, column=0, sticky='w', padx=5, pady=2)
                name_label.bind('<Button-1>', lambda e, p=item_path, d=is_dir: self.open_item(p, d))

                size_label = tk.Label(self.scrollable_frame, text=str(size) if size != "—" else size,
                                      bg='#2d2d2d', fg='white')
                size_label.grid(row=row, column=1, sticky='w', padx=5)

                modified_label = tk.Label(self.scrollable_frame, text=modified,
                                          bg='#2d2d2d', fg='white')
                modified_label.grid(row=row, column=2, sticky='w', padx=5)

                type_label = tk.Label(self.scrollable_frame, text=file_type,
                                      bg='#2d2d2d', fg='white')
                type_label.grid(row=row, column=3, sticky='w', padx=5)
            except:
                pass

    def open_item(self, path, is_dir):
        if is_dir:
            self.current_path = path
            self.refresh_view()
        else:
            if path.endswith('.py'):
                self.run_python_file(path)
            else:
                try:
                    os.startfile(path) if os.name == 'nt' else subprocess.run(['open', path])
                except:
                    messagebox.showerror("Error", "Cannot open file")

    def run_python_file(self, file_path):
        # Notify task manager
        if self.task_manager:
            self.task_manager.run_python_process(file_path)

        # Show CLI and run
        if not self.cli_visible:
            self.toggle_cli()

        thread = threading.Thread(target=self.execute_python_file, args=(file_path,))
        thread.daemon = True
        thread.start()

    def execute_python_file(self, file_path):
        self.parent.after(0, lambda: self.cli_text.insert(tk.END, f"\n▶ Running: {file_path}\n"))
        try:
            process = subprocess.Popen(['python', file_path],
                                       stdout=subprocess.PIPE,
                                       stderr=subprocess.PIPE,
                                       text=True)

            for line in process.stdout:
                self.parent.after(0, lambda l=line: self.cli_text.insert(tk.END, l))

            process.wait()
            self.parent.after(0, lambda: self.cli_text.insert(tk.END,
                                                              f"\n✓ Process completed with code: {process.returncode}\n"))
        except Exception as e:
            self.parent.after(0, lambda: self.cli_text.insert(tk.END, f"\n✗ Error: {e}\n"))

    def create_file(self):
        name = tk.simpledialog.askstring("Create File", "Enter file name:")
        if name:
            file_path = os.path.join(self.current_path, name)
            try:
                with open(file_path, 'w') as f:
                    f.write("")
                self.db.add_file(file_path, name, os.path.splitext(name)[1], 0)
                self.refresh_view()
            except Exception as e:
                messagebox.showerror("Error", f"Cannot create file: {e}")

    def create_folder(self):
        name = tk.simpledialog.askstring("Create Folder", "Enter folder name:")
        if name:
            folder_path = os.path.join(self.current_path, name)
            try:
                os.mkdir(folder_path)
                self.db.add_folder(name, self.current_path)
                self.refresh_view()
            except Exception as e:
                messagebox.showerror("Error", f"Cannot create folder: {e}")

    def delete_item(self):
        selection = filedialog.askopenfilename(initialdir=self.current_path)
        if selection and messagebox.askyesno("Confirm", f"Delete {os.path.basename(selection)}?"):
            try:
                if os.path.isdir(selection):
                    shutil.rmtree(selection)
                else:
                    os.remove(selection)
                self.db.delete_file(selection)
                self.refresh_view()
            except Exception as e:
                messagebox.showerror("Error", f"Cannot delete: {e}")

    def edit_file(self):
        selection = filedialog.askopenfilename(initialdir=self.current_path)
        if selection and selection.endswith('.txt'):
            try:
                os.startfile(selection) if os.name == 'nt' else subprocess.run(['open', selection])
            except:
                messagebox.showerror("Error", "Cannot edit file")
        elif selection:
            messagebox.showinfo("Info", "Only text files can be edited")

    def change_layout(self, mode):
        self.view_mode = mode
        self.refresh_view()

    def show_sort_menu(self):
        menu = tk.Menu(self.parent, tearoff=0)
        menu.add_command(label="By Name", command=lambda: self.sort_items("name"))
        menu.add_command(label="By Size", command=lambda: self.sort_items("size"))
        menu.add_command(label="By Date", command=lambda: self.sort_items("date"))
        menu.add_command(label="By Type", command=lambda: self.sort_items("type"))
        menu.post(self.parent.winfo_pointerx(), self.parent.winfo_pointery())

    def sort_items(self, sort_by):
        # Implement sorting logic
        pass

    def search_files(self, event=None):
        query = self.search_var.get()
        if query:
            results = self.db.search_files(query)
            # Display search results
        else:
            self.refresh_view()

    def update_database(self):
        try:
            for item in os.listdir(self.current_path):
                item_path = os.path.join(self.current_path, item)
                if os.path.isfile(item_path):
                    size = os.path.getsize(item_path)
                    file_type = os.path.splitext(item)[1]
                    self.db.add_file(item_path, item, file_type, size)
        except:
            pass

    def go_back(self):
        # Implement navigation history
        pass

    def go_forward(self):
        # Implement navigation history
        pass

    def go_up(self):
        parent = os.path.dirname(self.current_path)
        if parent != self.current_path:
            self.current_path = parent
            self.refresh_view()

    def navigate_to_path(self, event=None):
        new_path = self.path_var.get()
        if os.path.exists(new_path):
            self.current_path = new_path
            self.refresh_view()
        else:
            messagebox.showerror("Error", "Path does not exist")

    def show_context_menu(self, event, path):
        menu = tk.Menu(self.parent, tearoff=0)
        menu.add_command(label="Open", command=lambda: self.open_item(path, os.path.isdir(path)))
        menu.add_command(label="Delete", command=lambda: self.delete_item())
        menu.add_separator()
        menu.add_command(label="Properties", command=lambda: self.show_properties(path))
        menu.post(event.x_root, event.y_root)

    def show_properties(self, path):
        stats = os.stat(path)
        info = f"Path: {path}\nSize: {stats.st_size} bytes\nModified: {datetime.fromtimestamp(stats.st_mtime)}"
        messagebox.showinfo("Properties", info)