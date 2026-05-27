import tkinter as tk
from tkinter import ttk
import random
from collections import OrderedDict


class VirtualMemory:
    def __init__(self, parent):
        self.parent = parent
        self.page_table = {}
        self.frames = 16
        self.page_faults = 0
        self.page_hits = 0
        self.replacement_algorithm = "FIFO"
        self.page_queue = []
        self.lru_cache = OrderedDict()

        self.setup_ui()

    def setup_ui(self):
        # Control frame
        control_frame = tk.Frame(self.parent, bg='#1e1e1e')
        control_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(control_frame, text="Page Replacement:", bg='#1e1e1e', fg='white').pack(side=tk.LEFT, padx=5)
        self.algorithm_var = tk.StringVar(value="FIFO")
        algorithms = ["FIFO", "LRU", "Optimal", "Clock", "LFU"]
        algo_menu = ttk.Combobox(control_frame, textvariable=self.algorithm_var, values=algorithms, width=12)
        algo_menu.pack(side=tk.LEFT, padx=5)
        algo_menu.bind('<<ComboboxSelected>>', self.change_algorithm)

        tk.Label(control_frame, text="Page Reference:", bg='#1e1e1e', fg='white').pack(side=tk.LEFT, padx=5)
        self.ref_entry = tk.Entry(control_frame, width=20, bg='#3c3c3c', fg='white')
        self.ref_entry.pack(side=tk.LEFT, padx=5)

        tk.Button(control_frame, text="Generate", command=self.generate_reference,
                  bg='#3c3c3c', fg='white').pack(side=tk.LEFT, padx=5)

        tk.Button(control_frame, text="Simulate", command=self.simulate_page_replacement,
                  bg='#3c3c3c', fg='white').pack(side=tk.LEFT, padx=5)

        # Page table display
        table_frame = tk.LabelFrame(self.parent, text="Page Table", bg='#2d2d2d', fg='white')
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        columns = ('Page', 'Frame', 'Valid', 'Modified')
        self.page_table_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=8)

        for col in columns:
            self.page_table_tree.heading(col, text=col)
            self.page_table_tree.column(col, width=80)

        self.page_table_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Memory display
        memory_frame = tk.LabelFrame(self.parent, text="Physical Memory (Frames)", bg='#2d2d2d', fg='white')
        memory_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.memory_canvas = tk.Canvas(memory_frame, height=200, bg='#1e1e1e', highlightthickness=0)
        self.memory_canvas.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Stats frame
        stats_frame = tk.Frame(self.parent, bg='#1e1e1e')
        stats_frame.pack(fill=tk.X, padx=10, pady=5)

        self.hit_ratio_label = tk.Label(stats_frame, text="Hit Ratio: 0%", bg='#1e1e1e', fg='#00ff00')
        self.hit_ratio_label.pack(side=tk.LEFT, padx=10)

        self.fault_count_label = tk.Label(stats_frame, text="Page Faults: 0", bg='#1e1e1e', fg='#00ff00')
        self.fault_count_label.pack(side=tk.LEFT, padx=10)

        self.replacement_activity = tk.Text(stats_frame, height=5, bg='#0a0a0a', fg='#00ff00', font=('Consolas', 9))
        self.replacement_activity.pack(fill=tk.X, pady=5)

    def change_algorithm(self, event=None):
        self.replacement_algorithm = self.algorithm_var.get()

    def generate_reference(self):
        # Generate random page reference string
        ref_string = [random.randint(0, 31) for _ in range(20)]
        self.ref_entry.delete(0, tk.END)
        self.ref_entry.insert(0, ' '.join(map(str, ref_string)))

    def simulate_page_replacement(self):
        # Reset state
        self.page_table = {}
        self.page_faults = 0
        self.page_hits = 0
        self.page_queue = []
        self.lru_cache = OrderedDict()
        self.replacement_activity.delete('1.0', tk.END)

        # Get reference string
        ref_string = list(map(int, self.ref_entry.get().split()))

        # Simulate based on algorithm
        for page in ref_string:
            if self.replacement_algorithm == "FIFO":
                self.fifo_replace(page)
            elif self.replacement_algorithm == "LRU":
                self.lru_replace(page)
            elif self.replacement_algorithm == "Optimal":
                self.optimal_replace(page, ref_string, ref_string.index(page))
            elif self.replacement_algorithm == "Clock":
                self.clock_replace(page)
            elif self.replacement_algorithm == "LFU":
                self.lfu_replace(page)

        # Update display
        self.update_page_table_display()
        self.draw_memory()
        self.update_stats()

    def fifo_replace(self, page):
        if page in self.page_table:
            self.page_hits += 1
            self.log_activity(f"Page {page}: HIT")
            return

        self.page_faults += 1

        if len(self.page_table) >= self.frames:
            # Remove oldest page
            oldest = self.page_queue.pop(0)
            del self.page_table[oldest]
            self.log_activity(f"Page {page}: FAULT - Replaced {oldest}")
        else:
            self.log_activity(f"Page {page}: FAULT - Loaded into memory")

        # Add new page
        frame = len(self.page_table)
        self.page_table[page] = {'frame': frame, 'valid': 1, 'modified': 0}
        self.page_queue.append(page)

    def lru_replace(self, page):
        if page in self.page_table:
            self.page_hits += 1
            self.log_activity(f"Page {page}: HIT")
            # Move to end (most recently used)
            self.lru_cache.move_to_end(page)
            return

        self.page_faults += 1

        if len(self.page_table) >= self.frames:
            # Remove least recently used
            lru_page, _ = self.lru_cache.popitem(last=False)
            del self.page_table[lru_page]
            self.log_activity(f"Page {page}: FAULT - Replaced {lru_page}")
        else:
            self.log_activity(f"Page {page}: FAULT - Loaded into memory")

        # Add new page
        frame = len(self.page_table)
        self.page_table[page] = {'frame': frame, 'valid': 1, 'modified': 0}
        self.lru_cache[page] = True

    def optimal_replace(self, page, ref_string, current_index):
        if page in self.page_table:
            self.page_hits += 1
            self.log_activity(f"Page {page}: HIT")
            return

        self.page_faults += 1

        if len(self.page_table) >= self.frames:
            # Find page that won't be used for the longest time
            farthest = -1
            to_replace = None

            for p in self.page_table:
                # Find next use of this page
                try:
                    next_use = ref_string[current_index + 1:].index(p)
                except ValueError:
                    # Page never used again - perfect candidate
                    to_replace = p
                    break

                if next_use > farthest:
                    farthest = next_use
                    to_replace = p

            del self.page_table[to_replace]
            self.log_activity(f"Page {page}: FAULT - Replaced {to_replace}")
        else:
            self.log_activity(f"Page {page}: FAULT - Loaded into memory")

        frame = len(self.page_table)
        self.page_table[page] = {'frame': frame, 'valid': 1, 'modified': 0}

    def clock_replace(self, page):
        if not hasattr(self, 'clock_hand'):
            self.clock_hand = 0
            self.reference_bits = {}

        if page in self.page_table:
            self.page_hits += 1
            self.reference_bits[page] = 1
            self.log_activity(f"Page {page}: HIT")
            return

        self.page_faults += 1

        if len(self.page_table) >= self.frames:
            # Clock algorithm
            while True:
                current_pages = list(self.page_table.keys())
                if self.clock_hand >= len(current_pages):
                    self.clock_hand = 0

                current_page = current_pages[self.clock_hand]

                if self.reference_bits.get(current_page, 0) == 0:
                    # Replace this page
                    del self.page_table[current_page]
                    del self.reference_bits[current_page]
                    self.log_activity(f"Page {page}: FAULT - Replaced {current_page}")
                    break
                else:
                    # Give second chance
                    self.reference_bits[current_page] = 0
                    self.clock_hand += 1

            self.clock_hand += 1
        else:
            self.log_activity(f"Page {page}: FAULT - Loaded into memory")

        frame = len(self.page_table)
        self.page_table[page] = {'frame': frame, 'valid': 1, 'modified': 0}
        self.reference_bits[page] = 1

    def lfu_replace(self, page):
        if not hasattr(self, 'frequency'):
            self.frequency = {}

        if page in self.page_table:
            self.page_hits += 1
            self.frequency[page] = self.frequency.get(page, 0) + 1
            self.log_activity(f"Page {page}: HIT (Frequency: {self.frequency[page]})")
            return

        self.page_faults += 1

        if len(self.page_table) >= self.frames:
            # Find least frequently used page
            min_freq = min(self.frequency.get(p, 0) for p in self.page_table)
            candidates = [p for p in self.page_table if self.frequency.get(p, 0) == min_freq]
            to_replace = candidates[0]  # If tie, choose first

            del self.page_table[to_replace]
            del self.frequency[to_replace]
            self.log_activity(f"Page {page}: FAULT - Replaced {to_replace} (Freq: {min_freq})")
        else:
            self.log_activity(f"Page {page}: FAULT - Loaded into memory")

        frame = len(self.page_table)
        self.page_table[page] = {'frame': frame, 'valid': 1, 'modified': 0}
        self.frequency[page] = 1

    def log_activity(self, message):
        self.replacement_activity.insert(tk.END, f"{message}\n")
        self.replacement_activity.see(tk.END)

    def update_page_table_display(self):
        for item in self.page_table_tree.get_children():
            self.page_table_tree.delete(item)

        for page, info in sorted(self.page_table.items()):
            self.page_table_tree.insert('', 'end', values=(
                page, info['frame'], info['valid'], info['modified']
            ))

    def draw_memory(self):
        self.memory_canvas.delete("all")

        frame_height = 20
        y = 20

        for frame in range(self.frames):
            # Find page in this frame
            page = None
            for p, info in self.page_table.items():
                if info['frame'] == frame:
                    page = p
                    break

            if page is not None:
                color = '#3c8c3c'
                label = f"Frame {frame}: Page {page}"
            else:
                color = '#5c5c5c'
                label = f"Frame {frame}: Empty"

            self.memory_canvas.create_rectangle(50, y, 400, y + frame_height, fill=color, outline='white')
            self.memory_canvas.create_text(225, y + frame_height / 2, text=label, fill='white', font=('Arial', 9))

            y += frame_height

    def update_stats(self):
        total_accesses = self.page_hits + self.page_faults
        hit_ratio = (self.page_hits / total_accesses) * 100 if total_accesses > 0 else 0

        self.hit_ratio_label.config(text=f"Hit Ratio: {hit_ratio:.1f}%")
        self.fault_count_label.config(text=f"Page Faults: {self.page_faults}")