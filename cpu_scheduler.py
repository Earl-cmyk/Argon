import tkinter as tk
from tkinter import ttk
import threading
import time
from queue import Queue
import subprocess
import os
from database import Database


class CPUScheduler:
    def __init__(self, parent, task_manager):
        self.parent = parent
        self.task_manager = task_manager
        self.process_queue = []
        self.current_process = None
        self.scheduling_algorithm = "FCFS"
        self.time_quantum = 2
        self.running = False
        self.processes = {}

        self.setup_ui()

    def setup_ui(self):
        # Control frame
        control_frame = tk.Frame(self.parent, bg='#1e1e1e')
        control_frame.pack(fill=tk.X, padx=10, pady=5)

        # Algorithm selection
        tk.Label(control_frame, text="Algorithm:", bg='#1e1e1e', fg='white').pack(side=tk.LEFT, padx=5)
        self.algorithm_var = tk.StringVar(value="FCFS")
        algorithms = ["FCFS", "SJF", "Priority", "Round Robin"]
        algo_menu = ttk.Combobox(control_frame, textvariable=self.algorithm_var, values=algorithms, width=12)
        algo_menu.pack(side=tk.LEFT, padx=5)
        algo_menu.bind('<<ComboboxSelected>>', self.change_algorithm)

        # Time quantum for RR
        tk.Label(control_frame, text="Quantum:", bg='#1e1e1e', fg='white').pack(side=tk.LEFT, padx=5)
        self.quantum_entry = tk.Entry(control_frame, width=5, bg='#3c3c3c', fg='white')
        self.quantum_entry.insert(0, "2")
        self.quantum_entry.pack(side=tk.LEFT, padx=5)

        # Preemptive/Non-preemptive
        self.preemptive_var = tk.BooleanVar()
        preemptive_cb = tk.Checkbutton(control_frame, text="Preemptive", variable=self.preemptive_var,
                                       bg='#1e1e1e', fg='white', selectcolor='#1e1e1e')
        preemptive_cb.pack(side=tk.LEFT, padx=10)

        # Control buttons
        self.start_btn = tk.Button(control_frame, text="Start Scheduler", command=self.start_scheduler,
                                   bg='#3c3c3c', fg='white')
        self.start_btn.pack(side=tk.RIGHT, padx=5)

        self.stop_btn = tk.Button(control_frame, text="Stop", command=self.stop_scheduler,
                                  bg='#3c3c3c', fg='white', state=tk.DISABLED)
        self.stop_btn.pack(side=tk.RIGHT, padx=5)

        # Process table
        table_frame = tk.LabelFrame(self.parent, text="Process Table", bg='#2d2d2d', fg='white')
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        columns = ('PID', 'Name', 'Arrival', 'Burst', 'Priority', 'Waiting', 'Turnaround')
        self.process_table = ttk.Treeview(table_frame, columns=columns, show='headings', height=8)

        for col in columns:
            self.process_table.heading(col, text=col)
            self.process_table.column(col, width=70)

        self.process_table.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Gantt chart area
        gantt_frame = tk.LabelFrame(self.parent, text="Gantt Chart", bg='#2d2d2d', fg='white')
        gantt_frame.pack(fill=tk.X, padx=10, pady=5)

        self.gantt_canvas = tk.Canvas(gantt_frame, height=100, bg='#1e1e1e', highlightthickness=0)
        self.gantt_canvas.pack(fill=tk.X, padx=5, pady=5)

        # Stats display
        stats_frame = tk.Frame(self.parent, bg='#1e1e1e')
        stats_frame.pack(fill=tk.X, padx=10, pady=5)

        self.avg_waiting_label = tk.Label(stats_frame, text="Avg Waiting: 0", bg='#1e1e1e', fg='#00ff00')
        self.avg_waiting_label.pack(side=tk.LEFT, padx=10)

        self.avg_turnaround_label = tk.Label(stats_frame, text="Avg Turnaround: 0", bg='#1e1e1e', fg='#00ff00')
        self.avg_turnaround_label.pack(side=tk.LEFT, padx=10)

        self.cpu_util_label = tk.Label(stats_frame, text="CPU Utilization: 0%", bg='#1e1e1e', fg='#00ff00')
        self.cpu_util_label.pack(side=tk.LEFT, padx=10)

    def change_algorithm(self, event=None):
        self.scheduling_algorithm = self.algorithm_var.get()
        if self.scheduling_algorithm == "Round Robin":
            self.time_quantum = int(self.quantum_entry.get())

    def add_process(self, file_path):
        import os
        from database import Database
        db = Database()

        pid = db.add_process(
            process_name=os.path.basename(file_path),
            file_path=file_path,
            burst_time=5,  # Simulated burst time
            priority=3,
            memory_usage=50
        )

        self.processes[pid] = {
            'name': os.path.basename(file_path),
            'arrival_time': len(self.process_queue),
            'burst_time': 5,
            'remaining_time': 5,
            'priority': 3,
            'file_path': file_path,
            'waiting_time': 0,
            'turnaround_time': 0
        }

        self.update_process_table()

        # Add to queue
        self.process_queue.append(pid)

    def update_process_table(self):
        for item in self.process_table.get_children():
            self.process_table.delete(item)

        for pid, proc in self.processes.items():
            self.process_table.insert('', 'end', values=(
                pid, proc['name'][:10], proc['arrival_time'],
                proc['burst_time'], proc['priority'],
                proc['waiting_time'], proc['turnaround_time']
            ))

    def start_scheduler(self):
        if not self.running:
            self.running = True
            self.start_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.NORMAL)
            threading.Thread(target=self.schedule_processes, daemon=True).start()

    def stop_scheduler(self):
        self.running = False
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)

    def schedule_processes(self):
        while self.running and self.process_queue:
            if self.scheduling_algorithm == "FCFS":
                self.fcfs_schedule()
            elif self.scheduling_algorithm == "SJF":
                self.sjf_schedule()
            elif self.scheduling_algorithm == "Priority":
                self.priority_schedule()
            elif self.scheduling_algorithm == "Round Robin":
                self.round_robin_schedule()

            time.sleep(0.5)

    def fcfs_schedule(self):
        if self.process_queue:
            pid = self.process_queue.pop(0)
            self.execute_process(pid)

    def sjf_schedule(self):
        if self.process_queue:
            # Sort by burst time
            self.process_queue.sort(key=lambda p: self.processes[p]['burst_time'])
            pid = self.process_queue.pop(0)
            self.execute_process(pid)

    def priority_schedule(self):
        if self.process_queue:
            # Sort by priority (lower number = higher priority)
            self.process_queue.sort(key=lambda p: self.processes[p]['priority'])
            pid = self.process_queue.pop(0)
            self.execute_process(pid)

    def round_robin_schedule(self):
        if self.process_queue:
            pid = self.process_queue.pop(0)
            self.execute_process(pid, quantum=self.time_quantum)

    def execute_process(self, pid, quantum=None):
        process = self.processes[pid]

        # Update process state to RUNNING
        if hasattr(self.task_manager, 'process_visualizer'):
            self.task_manager.process_visualizer.update_process_state(pid, 'RUNNING')

        # Update Gantt chart
        self.update_gantt_chart(pid)

        # Simulate execution
        exec_time = min(quantum, process['remaining_time']) if quantum else process['remaining_time']

        for _ in range(exec_time):
            if not self.running:
                break
            time.sleep(0.5)  # Simulate CPU burst

        process['remaining_time'] -= exec_time

        # Calculate waiting and turnaround times
        for other_pid in self.processes:
            if other_pid != pid and self.processes[other_pid]['remaining_time'] > 0:
                self.processes[other_pid]['waiting_time'] += exec_time

        if process['remaining_time'] <= 0:
            # Process completed
            process['turnaround_time'] = process['waiting_time'] + process['burst_time']

            # Run actual Python file
            self.run_actual_python_file(process['file_path'])

            # Update state to TERMINATED
            if hasattr(self.task_manager, 'process_visualizer'):
                self.task_manager.process_visualizer.update_process_state(pid, 'TERMINATED')

            # Remove process
            del self.processes[pid]
        else:
            # Not completed, add back to queue
            if quantum:
                self.process_queue.append(pid)

            # Update state back to READY
            if hasattr(self.task_manager, 'process_visualizer'):
                self.task_manager.process_visualizer.update_process_state(pid, 'READY')

        self.update_process_table()
        self.update_statistics()

    def run_actual_python_file(self, file_path):
        try:
            subprocess.Popen(['python', file_path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        except Exception as e:
            print(f"Error running {file_path}: {e}")

    def update_gantt_chart(self, pid):
        self.gantt_canvas.delete("all")
        width = 800
        height = 80

        # Draw process block
        x = 10 + len(self.gantt_canvas.find_all()) * 60
        if x < width - 60:
            self.gantt_canvas.create_rectangle(x, 10, x + 50, height, fill='#3c8c3c')
            self.gantt_canvas.create_text(x + 25, height // 2, text=f"P{pid}", fill='white')

    def update_statistics(self):
        if not self.processes:
            self.avg_waiting_label.config(text="Avg Waiting: 0")
            self.avg_turnaround_label.config(text="Avg Turnaround: 0")
            self.cpu_util_label.config(text="CPU Utilization: 0%")
            return

        total_waiting = sum(p['waiting_time'] for p in self.processes.values())
        total_turnaround = sum(p['turnaround_time'] for p in self.processes.values())
        total_burst = sum(p['burst_time'] for p in self.processes.values())

        avg_waiting = total_waiting / len(self.processes)
        avg_turnaround = total_turnaround / len(self.processes)
        cpu_util = (total_burst / (total_burst + total_waiting)) * 100 if total_burst + total_waiting > 0 else 0

        self.avg_waiting_label.config(text=f"Avg Waiting: {avg_waiting:.2f}")
        self.avg_turnaround_label.config(text=f"Avg Turnaround: {avg_turnaround:.2f}")
        self.cpu_util_label.config(text=f"CPU Utilization: {cpu_util:.1f}%")