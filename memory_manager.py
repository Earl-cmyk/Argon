import tkinter as tk
from tkinter import ttk
import random


class MemoryManager:
    def __init__(self, parent):
        self.parent = parent
        self.total_memory = 1024  # MB
        self.used_memory = 0
        self.allocation_algorithm = "First Fit"
        self.memory_blocks = []

        self.setup_ui()
        self.initialize_memory()

    def setup_ui(self):
        # Control frame
        control_frame = tk.Frame(self.parent, bg='#1e1e1e')
        control_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(control_frame, text="Allocation Algorithm:", bg='#1e1e1e', fg='white').pack(side=tk.LEFT, padx=5)
        self.algorithm_var = tk.StringVar(value="First Fit")
        algorithms = ["First Fit", "Best Fit", "Worst Fit"]
        algo_menu = ttk.Combobox(control_frame, textvariable=self.algorithm_var, values=algorithms, width=12)
        algo_menu.pack(side=tk.LEFT, padx=5)
        algo_menu.bind('<<ComboboxSelected>>', self.change_algorithm)

        tk.Label(control_frame, text=f"Total Memory: {self.total_memory} MB", bg='#1e1e1e', fg='#00ff00').pack(
            side=tk.RIGHT, padx=10)

        # Memory visualization
        memory_frame = tk.LabelFrame(self.parent, text="Memory Layout", bg='#2d2d2d', fg='white')
        memory_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.memory_canvas = tk.Canvas(memory_frame, height=400, bg='#1e1e1e', highlightthickness=0)
        self.memory_canvas.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Stats frame
        stats_frame = tk.Frame(self.parent, bg='#1e1e1e')
        stats_frame.pack(fill=tk.X, padx=10, pady=5)

        self.utilization_label = tk.Label(stats_frame, text="Memory Utilization: 0%", bg='#1e1e1e', fg='#00ff00')
        self.utilization_label.pack(side=tk.LEFT, padx=10)

        self.fragmentation_label = tk.Label(stats_frame, text="Fragmentation: 0 MB", bg='#1e1e1e', fg='#00ff00')
        self.fragmentation_label.pack(side=tk.LEFT, padx=10)

        # Control buttons
        button_frame = tk.Frame(self.parent, bg='#1e1e1e')
        button_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Button(button_frame, text="Allocate Process", command=self.allocate_memory,
                  bg='#3c3c3c', fg='white').pack(side=tk.LEFT, padx=5)

        tk.Button(button_frame, text="Deallocate Process", command=self.deallocate_memory,
                  bg='#3c3c3c', fg='white').pack(side=tk.LEFT, padx=5)

    def initialize_memory(self):
        # Initialize with one free block
        self.memory_blocks = [{'start': 0, 'end': self.total_memory, 'size': self.total_memory, 'process': None}]
        self.draw_memory()

    def change_algorithm(self, event=None):
        self.allocation_algorithm = self.algorithm_var.get()

    def allocate_memory(self):
        # Simulate process allocation
        process_size = random.randint(10, 100)
        process_name = f"P{random.randint(1, 100)}"

        block_index = self.find_free_block(process_size)

        if block_index is not None:
            block = self.memory_blocks[block_index]
            remaining_size = block['size'] - process_size

            # Allocate the block
            allocated_block = {
                'start': block['start'],
                'end': block['start'] + process_size,
                'size': process_size,
                'process': process_name
            }

            # Update or remove the free block
            if remaining_size > 0:
                block['start'] = block['start'] + process_size
                block['size'] = remaining_size
                self.memory_blocks[block_index] = block
                self.memory_blocks.insert(block_index, allocated_block)
            else:
                self.memory_blocks[block_index] = allocated_block

            self.used_memory += process_size
            self.update_stats()
            self.draw_memory()
            return True

        return False

    def find_free_block(self, size):
        free_blocks = [(i, block) for i, block in enumerate(self.memory_blocks) if block['process'] is None]

        if not free_blocks:
            return None

        if self.allocation_algorithm == "First Fit":
            # Return first block that fits
            for i, block in free_blocks:
                if block['size'] >= size:
                    return i

        elif self.allocation_algorithm == "Best Fit":
            # Find smallest block that fits
            best_i = None
            best_size = float('inf')
            for i, block in free_blocks:
                if block['size'] >= size and block['size'] < best_size:
                    best_size = block['size']
                    best_i = i
            return best_i

        elif self.allocation_algorithm == "Worst Fit":
            # Find largest block
            worst_i = None
            worst_size = 0
            for i, block in free_blocks:
                if block['size'] >= size and block['size'] > worst_size:
                    worst_size = block['size']
                    worst_i = i
            return worst_i

        return None

    def deallocate_memory(self):
        # Find a process to deallocate
        for i, block in enumerate(self.memory_blocks):
            if block['process'] is not None:
                # Free this block
                block['process'] = None
                self.used_memory -= block['size']
                self.merge_free_blocks()
                self.update_stats()
                self.draw_memory()
                return True
        return False

    def merge_free_blocks(self):
        # Merge adjacent free blocks
        i = 0
        while i < len(self.memory_blocks) - 1:
            current = self.memory_blocks[i]
            next_block = self.memory_blocks[i + 1]

            if current['process'] is None and next_block['process'] is None:
                # Merge
                current['end'] = next_block['end']
                current['size'] += next_block['size']
                del self.memory_blocks[i + 1]
            else:
                i += 1

    def update_stats(self):
        utilization = (self.used_memory / self.total_memory) * 100
        self.utilization_label.config(text=f"Memory Utilization: {utilization:.1f}%")

        # Calculate fragmentation
        fragmentation = sum(block['size'] for block in self.memory_blocks if block['process'] is None)
        self.fragmentation_label.config(text=f"Fragmentation: {fragmentation} MB")

    def draw_memory(self):
        self.memory_canvas.delete("all")

        height = 380
        y = 20

        for block in self.memory_blocks:
            block_height = (block['size'] / self.total_memory) * height

            # Determine color
            if block['process'] is not None:
                color = '#3c8c3c'  # Allocated
                label = f"{block['process']} ({block['size']} MB)"
            else:
                color = '#5c5c5c'  # Free
                label = f"Free ({block['size']} MB)"

            # Draw block
            self.memory_canvas.create_rectangle(50, y, 300, y + block_height, fill=color, outline='white')
            self.memory_canvas.create_text(175, y + block_height / 2, text=label, fill='white', font=('Arial', 8))

            # Draw border
            self.memory_canvas.create_line(50, y, 300, y, fill='white')

            y += block_height

        # Draw bottom border
        self.memory_canvas.create_line(50, y, 300, y, fill='white')

        # Add memory labels
        self.memory_canvas.create_text(25, 20, text=f"0 MB", fill='white', anchor='w')
        self.memory_canvas.create_text(25, height + 20, text=f"{self.total_memory} MB", fill='white', anchor='w')