import tkinter as tk
from tkinter import ttk
import threading
import time
import os
from database import Database


class ProcessVisualizer:
    def __init__(self, parent):
        self.parent = parent
        self.processes = {}
        self.setup_ui()

    def setup_ui(self):
        # Main container
        self.container = tk.Frame(self.parent, bg='#1e1e1e')
        self.container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # State boxes
        states = ['NEW', 'READY', 'RUNNING', 'WAITING', 'TERMINATED']
        self.state_frames = {}

        for i, state in enumerate(states):
            frame = tk.LabelFrame(self.container, text=state, bg='#2d2d2d', fg='white',
                                  font=('Arial', 10, 'bold'))
            frame.grid(row=0, column=i, padx=5, pady=5, sticky='nsew')
            self.state_frames[state] = frame
            self.container.grid_columnconfigure(i, weight=1)

        # Transition arrows (simplified representation)
        arrows_frame = tk.Frame(self.container, bg='#1e1e1e')
        arrows_frame.grid(row=1, column=0, columnspan=5, pady=10)

        transitions = [
            ("Admitted", "NEW→READY"),
            ("Dispatch", "READY→RUNNING"),
            ("Interrupt", "RUNNING→READY"),
            ("I/O Wait", "RUNNING→WAITING"),
            ("I/O Complete", "WAITING→READY"),
            ("Exit", "RUNNING→TERMINATED"),
        ]

        for i, (text, trans) in enumerate(transitions):
            label = tk.Label(arrows_frame, text=f"{text}: {trans}", bg='#1e1e1e', fg='#00ff00',
                             font=('Arial', 8))
            label.grid(row=0, column=i, padx=5)

        # Process list
        list_frame = tk.LabelFrame(self.container, text="Active Processes", bg='#2d2d2d', fg='white')
        list_frame.grid(row=2, column=0, columnspan=5, pady=10, sticky='nsew')

        self.process_tree = ttk.Treeview(list_frame, columns=('PID', 'Name', 'State'), show='headings', height=6)
        self.process_tree.heading('PID', text='PID')
        self.process_tree.heading('Name', text='Process Name')
        self.process_tree.heading('State', text='State')
        self.process_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.container.grid_rowconfigure(2, weight=1)

    def add_process(self, file_path):
        import os
        from database import Database
        db = Database()

        pid = db.add_process(
            process_name=os.path.basename(file_path),
            file_path=file_path,
            burst_time=10,
            priority=5,
            memory_usage=100
        )

        self.processes[pid] = {
            'name': os.path.basename(file_path),
            'state': 'NEW',
            'file_path': file_path
        }

        self.add_process_to_tree(pid, os.path.basename(file_path), 'NEW')
        self.animate_transition(pid, 'NEW', 'READY', delay=1)

        return pid

    def add_process_to_tree(self, pid, name, state):
        self.process_tree.insert('', 'end', iid=pid, values=(pid, name[:20], state))

    def update_process_state(self, pid, new_state):
        if pid in self.processes:
            old_state = self.processes[pid]['state']
            self.processes[pid]['state'] = new_state
            self.process_tree.item(pid, values=(pid, self.processes[pid]['name'][:20], new_state))
            self.animate_transition(pid, old_state, new_state)

    def animate_transition(self, pid, from_state, to_state, delay=0):
        def animate():
            # Create flying object animation
            from_frame = self.state_frames.get(from_state)
            to_frame = self.state_frames.get(to_state)

            if from_frame and to_frame:
                # Get coordinates
                from_x = from_frame.winfo_rootx()
                from_y = from_frame.winfo_rooty()
                to_x = to_frame.winfo_rootx()
                to_y = to_frame.winfo_rooty()

                # Create animated circle
                canvas = tk.Canvas(self.parent, highlightthickness=0)
                canvas.place(x=0, y=0, width=self.parent.winfo_width(), height=self.parent.winfo_height())

                # Calculate relative coordinates
                start_x = from_x - self.parent.winfo_rootx()
                start_y = from_y - self.parent.winfo_rooty() + 20
                end_x = to_x - self.parent.winfo_rootx()
                end_y = to_y - self.parent.winfo_rooty() + 20

                # Animate
                circle = canvas.create_oval(start_x - 5, start_y - 5, start_x + 5, start_y + 5, fill='yellow')

                steps = 20
                for i in range(steps + 1):
                    t = i / steps
                    x = start_x + (end_x - start_x) * t
                    y = start_y + (end_y - start_y) * t
                    canvas.coords(circle, x - 5, y - 5, x + 5, y + 5)
                    canvas.update()
                    time.sleep(0.02)

                canvas.destroy()

        if delay > 0:
            threading.Timer(delay, animate).start()
        else:
            animate()

    def remove_process(self, pid):
        if pid in self.processes:
            del self.processes[pid]
            self.process_tree.delete(pid)