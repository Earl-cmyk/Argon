import tkinter as tk
from tkinter import ttk
import random
import math


class StorageScheduler:
    def __init__(self, parent):
        self.parent = parent
        self.disk_requests = []
        self.current_position = 0
        self.direction = 1  # 1 for right, -1 for left
        self.algorithm = "FCFS"

        self.setup_ui()

    def setup_ui(self):
        # Control frame
        control_frame = tk.Frame(self.parent, bg='#1e1e1e')
        control_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(control_frame, text="Disk Algorithm:", bg='#1e1e1e', fg='white').pack(side=tk.LEFT, padx=5)
        self.algorithm_var = tk.StringVar(value="FCFS")
        algorithms = ["FCFS", "SSTF", "SCAN", "C-SCAN", "LOOK", "C-LOOK"]
        algo_menu = ttk.Combobox(control_frame, textvariable=self.algorithm_var, values=algorithms, width=10)
        algo_menu.pack(side=tk.LEFT, padx=5)
        algo_menu.bind('<<ComboboxSelected>>', self.change_algorithm)

        tk.Label(control_frame, text="Requests:", bg='#1e1e1e', fg='white').pack(side=tk.LEFT, padx=5)
        self.req_entry = tk.Entry(control_frame, width=30, bg='#3c3c3c', fg='white')
        self.req_entry.pack(side=tk.LEFT, padx=5)

        tk.Button(control_frame, text="Generate", command=self.generate_requests,
                  bg='#3c3c3c', fg='white').pack(side=tk.LEFT, padx=5)

        tk.Button(control_frame, text="Simulate", command=self.simulate_disk_scheduling,
                  bg='#3c3c3c', fg='white').pack(side=tk.LEFT, padx=5)

        # Disk visualization
        disk_frame = tk.LabelFrame(self.parent, text="Disk Head Movement", bg='#2d2d2d', fg='white')
        disk_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.disk_canvas = tk.Canvas(disk_frame, height=300, bg='#1e1e1e', highlightthickness=0)
        self.disk_canvas.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Request queue display
        queue_frame = tk.LabelFrame(self.parent, text="Request Queue", bg='#2d2d2d', fg='white')
        queue_frame.pack(fill=tk.X, padx=10, pady=5)

        self.queue_text = tk.Text(queue_frame, height=4, bg='#0a0a0a', fg='#00ff00', font=('Consolas', 10))
        self.queue_text.pack(fill=tk.X, padx=5, pady=5)

        # Stats frame
        stats_frame = tk.Frame(self.parent, bg='#1e1e1e')
        stats_frame.pack(fill=tk.X, padx=10, pady=5)

        self.seek_time_label = tk.Label(stats_frame, text="Total Seek Time: 0", bg='#1e1e1e', fg='#00ff00')
        self.seek_time_label.pack(side=tk.LEFT, padx=10)

        self.avg_seek_label = tk.Label(stats_frame, text="Avg Seek Time: 0", bg='#1e1e1e', fg='#00ff00')
        self.avg_seek_label.pack(side=tk.LEFT, padx=10)

        self.movement_label = tk.Label(stats_frame, text="Head Movements: 0", bg='#1e1e1e', fg='#00ff00')
        self.movement_label.pack(side=tk.LEFT, padx=10)

    def change_algorithm(self, event=None):
        self.algorithm = self.algorithm_var.get()

    def generate_requests(self):
        # Generate random disk requests (0-199)
        requests = [random.randint(0, 199) for _ in range(8)]
        self.req_entry.delete(0, tk.END)
        self.req_entry.insert(0, ' '.join(map(str, requests)))
        self.disk_requests = requests.copy()
        self.update_queue_display()

    def simulate_disk_scheduling(self):
        # Parse requests
        request_str = self.req_entry.get()
        self.disk_requests = list(map(int, request_str.split()))
        self.current_position = random.randint(0, 199)  # Starting position

        # Run selected algorithm
        if self.algorithm == "FCFS":
            self.fcfs()
        elif self.algorithm == "SSTF":
            self.sstf()
        elif self.algorithm == "SCAN":
            self.scan()
        elif self.algorithm == "C-SCAN":
            self.cscan()
        elif self.algorithm == "LOOK":
            self.look()
        elif self.algorithm == "C-LOOK":
            self.clook()

        self.draw_disk_graph()

    def fcfs(self):
        seek_sequence = [self.current_position] + self.disk_requests
        total_seek = 0

        for i in range(len(seek_sequence) - 1):
            distance = abs(seek_sequence[i + 1] - seek_sequence[i])
            total_seek += distance

        self.update_stats(total_seek, seek_sequence)
        return seek_sequence

    def sstf(self):
        pending = self.disk_requests.copy()
        seek_sequence = [self.current_position]
        total_seek = 0
        position = self.current_position

        while pending:
            # Find closest request
            closest = min(pending, key=lambda x: abs(x - position))
            distance = abs(closest - position)
            total_seek += distance
            position = closest
            seek_sequence.append(closest)
            pending.remove(closest)

        self.update_stats(total_seek, seek_sequence)
        return seek_sequence

    def scan(self):
        pending = self.disk_requests.copy()
        seek_sequence = [self.current_position]
        total_seek = 0
        position = self.current_position

        # Sort requests
        left = [r for r in pending if r < position]
        right = [r for r in pending if r > position]
        left.sort(reverse=True)
        right.sort()

        # SCAN algorithm (go right first)
        for request in right:
            distance = abs(request - position)
            total_seek += distance
            position = request
            seek_sequence.append(request)

        # Go to end if there are left requests
        if left:
            distance = abs(199 - position)
            total_seek += distance
            position = 199
            seek_sequence.append(199)

            for request in left:
                distance = abs(request - position)
                total_seek += distance
                position = request
                seek_sequence.append(request)

        self.update_stats(total_seek, seek_sequence)
        return seek_sequence

    def cscan(self):
        pending = self.disk_requests.copy()
        seek_sequence = [self.current_position]
        total_seek = 0
        position = self.current_position

        # Sort requests
        left = [r for r in pending if r < position]
        right = [r for r in pending if r > position]
        right.sort()
        left.sort()

        # C-SCAN algorithm
        for request in right:
            distance = abs(request - position)
            total_seek += distance
            position = request
            seek_sequence.append(request)

        # Jump to beginning
        if left:
            distance = abs(199 - position) + 199
            total_seek += distance
            position = 0
            seek_sequence.append(0)
            seek_sequence.append(199)

            for request in left:
                distance = abs(request - position)
                total_seek += distance
                position = request
                seek_sequence.append(request)

        self.update_stats(total_seek, seek_sequence)
        return seek_sequence

    def look(self):
        pending = self.disk_requests.copy()
        seek_sequence = [self.current_position]
        total_seek = 0
        position = self.current_position

        # Sort requests
        left = [r for r in pending if r < position]
        right = [r for r in pending if r > position]
        right.sort()
        left.sort(reverse=True)

        # LOOK algorithm
        for request in right:
            distance = abs(request - position)
            total_seek += distance
            position = request
            seek_sequence.append(request)

        # Service left requests
        for request in left:
            distance = abs(request - position)
            total_seek += distance
            position = request
            seek_sequence.append(request)

        self.update_stats(total_seek, seek_sequence)
        return seek_sequence

    def clook(self):
        pending = self.disk_requests.copy()
        seek_sequence = [self.current_position]
        total_seek = 0
        position = self.current_position

        # Sort requests
        left = [r for r in pending if r < position]
        right = [r for r in pending if r > position]
        right.sort()
        left.sort()

        # C-LOOK algorithm
        for request in right:
            distance = abs(request - position)
            total_seek += distance
            position = request
            seek_sequence.append(request)

        # Jump to first left request
        if left:
            distance = abs(right[-1] - left[0]) if right else abs(position - left[0])
            total_seek += distance
            position = left[0]
            seek_sequence.append(left[0])

            for request in left[1:]:
                distance = abs(request - position)
                total_seek += distance
                position = request
                seek_sequence.append(request)

        self.update_stats(total_seek, seek_sequence)
        return seek_sequence

    def update_stats(self, total_seek, seek_sequence):
        avg_seek = total_seek / (len(seek_sequence) - 1) if len(seek_sequence) > 1 else 0

        self.seek_time_label.config(text=f"Total Seek Time: {total_seek}")
        self.avg_seek_label.config(text=f"Avg Seek Time: {avg_seek:.2f}")
        self.movement_label.config(text=f"Head Movements: {len(seek_sequence) - 1}")

        # Store for graph
        self.seek_sequence = seek_sequence

    def draw_disk_graph(self):
        self.disk_canvas.delete("all")

        if not hasattr(self, 'seek_sequence'):
            return

        width = 700
        height = 250
        padding = 50

        # Draw axes
        self.disk_canvas.create_line(padding, height - padding, width - padding, height - padding,
                                     fill='white')  # X axis
        self.disk_canvas.create_line(padding, padding, padding, height - padding, fill='white')  # Y axis

        # Label axes
        self.disk_canvas.create_text(width // 2, height - padding + 20, text="Request Sequence", fill='white')
        self.disk_canvas.create_text(padding - 20, height // 2, text="Cylinder", fill='white', angle=90)

        # Plot head movement
        if len(self.seek_sequence) > 1:
            x_step = (width - 2 * padding) / (len(self.seek_sequence) - 1)

            for i in range(len(self.seek_sequence) - 1):
                x1 = padding + i * x_step
                y1 = height - padding - (self.seek_sequence[i] / 199) * (height - 2 * padding)
                x2 = padding + (i + 1) * x_step
                y2 = height - padding - (self.seek_sequence[i + 1] / 199) * (height - 2 * padding)

                # Draw line
                self.disk_canvas.create_line(x1, y1, x2, y2, fill='#3c8c3c', width=2)

                # Draw points
                self.disk_canvas.create_oval(x1 - 3, y1 - 3, x1 + 3, y1 + 3, fill='yellow')

            # Draw last point
            x_last = padding + (len(self.seek_sequence) - 1) * x_step
            y_last = height - padding - (self.seek_sequence[-1] / 199) * (height - 2 * padding)
            self.disk_canvas.create_oval(x_last - 3, y_last - 3, x_last + 3, y_last + 3, fill='yellow')

            # Add labels for important points
            for i, pos in enumerate(self.seek_sequence[:5]):  # Show first few
                x = padding + i * x_step
                y = height - padding - (pos / 199) * (height - 2 * padding)
                self.disk_canvas.create_text(x, y - 10, text=str(pos), fill='white', font=('Arial', 8))

    def update_queue_display(self):
        self.queue_text.delete('1.0', tk.END)
        self.queue_text.insert('1.0', f"Current Position: {self.current_position}\n")
        self.queue_text.insert(tk.END, f"Request Queue: {self.disk_requests}")