import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import threading
import time
import random
import math


class DiningPhilosophersApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Dining Philosophers Simulation")

        # UI Elements
        self.create_input_panel()
        self.create_visualization_panel()
        self.create_chart_panel()
        self.create_log_panel()

        self.philosophers = []
        self.forks = []
        self.stop_simulation = False

    def create_input_panel(self):
        frame = ttk.LabelFrame(self.root, text="Controls")
        frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        ttk.Label(frame, text="Number of Philosophers:").grid(row=0, column=0, padx=5, pady=5)
        self.num_philosophers_entry = ttk.Entry(frame, width=10)
        self.num_philosophers_entry.grid(row=0, column=1, padx=5, pady=5)
        self.num_philosophers_entry.insert(0, "5")

        self.start_button = ttk.Button(frame, text="Start", command=self.start_simulation)
        self.start_button.grid(row=1, column=0, padx=5, pady=5)

        self.stop_button = ttk.Button(frame, text="Stop", command=self.stop_simulation_command)
        self.stop_button.grid(row=1, column=1, padx=5, pady=5)

    def create_visualization_panel(self):
        frame = ttk.LabelFrame(self.root, text="Visualization")
        frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        self.visualization_canvas = tk.Canvas(frame, width=400, height=400, bg="white")
        self.visualization_canvas.pack()

    def create_chart_panel(self):
        frame = ttk.LabelFrame(self.root, text="Charts")
        frame.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")

        self.figure, self.ax = plt.subplots(figsize=(5, 3))
        self.ax.set_title("Philosopher Eating Count")
        self.ax.set_xlabel("Philosopher")
        self.ax.set_ylabel("Times Eaten")

        self.chart_canvas = FigureCanvasTkAgg(self.figure, frame)
        self.chart_canvas.get_tk_widget().pack()

    def create_log_panel(self):
        frame = ttk.LabelFrame(self.root, text="Logs")
        frame.grid(row=1, column=1, padx=10, pady=10, sticky="nsew")

        self.log_text = tk.Text(frame, height=10, width=50, state='disabled', bg='lightgrey')
        self.log_text.pack()

    def log(self, message):
        self.log_text.configure(state='normal')
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.configure(state='disabled')
        self.log_text.see(tk.END)

    def start_simulation(self):
        self.stop_simulation = False
        num_philosophers = int(self.num_philosophers_entry.get())
        self.initialize_simulation(num_philosophers)
        self.simulation_thread = threading.Thread(target=self.run_simulation)
        self.simulation_thread.start()

    def stop_simulation_command(self):
        self.stop_simulation = True
        self.log("Stopping simulation...")

    def initialize_simulation(self, num_philosophers):
        self.visualization_canvas.delete("all")
        self.philosophers = [{"name": f"P{i + 1}", "state": "Thinking", "eat_count": 0} for i in
                             range(num_philosophers)]
        self.forks = [threading.Lock() for _ in range(num_philosophers)]
        self.plot_chart()

    def run_simulation(self):
        while not self.stop_simulation:
            philosopher_id = random.randint(0, len(self.philosophers) - 1)
            threading.Thread(target=self.philosopher_cycle, args=(philosopher_id,)).start()
            time.sleep(1)

    def philosopher_cycle(self, philosopher_id):
        self.change_philosopher_state(philosopher_id, "Hungry")
        left_fork = self.forks[philosopher_id]
        right_fork = self.forks[(philosopher_id + 1) % len(self.forks)]

        # Try to acquire both forks
        with left_fork:
            acquired_right = right_fork.acquire(timeout=1)
            if acquired_right:
                try:
                    self.change_philosopher_state(philosopher_id, "Eating")
                    self.philosophers[philosopher_id]["eat_count"] += 1
                    self.plot_chart()
                    time.sleep(random.uniform(1, 3))
                finally:
                    right_fork.release()
        self.change_philosopher_state(philosopher_id, "Thinking")

    def change_philosopher_state(self, philosopher_id, new_state):
        philosopher = self.philosophers[philosopher_id]
        philosopher["state"] = new_state
        self.log(f"{philosopher['name']} is {new_state}.")
        self.update_visualization()

    def update_visualization(self):
        self.visualization_canvas.delete("all")
        num_philosophers = len(self.philosophers)
        angle_step = 360 / num_philosophers

        for i, philosopher in enumerate(self.philosophers):
            angle = angle_step * i
            x = 200 + 150 * math.sin(math.radians(angle))
            y = 200 - 150 * math.cos(math.radians(angle))
            color = "green" if philosopher["state"] == "Eating" else "yellow" if philosopher[
                                                                                     "state"] == "Hungry" else "blue"
            self.visualization_canvas.create_oval(x - 20, y - 20, x + 20, y + 20, fill=color)
            self.visualization_canvas.create_text(x, y, text=philosopher["name"])

    def plot_chart(self):
        self.ax.clear()
        self.ax.set_title("Philosopher Eating Count")
        philosophers = [p["name"] for p in self.philosophers]
        eat_counts = [p["eat_count"] for p in self.philosophers]
        self.ax.bar(philosophers, eat_counts, color='orange')
        self.chart_canvas.draw()


# Run the GUI application
root = tk.Tk()
app = DiningPhilosophersApp(root)
root.mainloop()
