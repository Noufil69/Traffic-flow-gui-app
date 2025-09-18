import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
from mpmath import findroot


def compute_optimal_g(k, m, total_time):
    """Compute optimal green times via Lagrange multipliers."""
    k = np.asarray(k, dtype=float)
    m = np.asarray(m, dtype=float)

    def equation(lam):
        return np.sum(np.sqrt(k / (m + lam))) - total_time

    lam_val = float(findroot(equation, 0.1))
    g = np.sqrt(k / (m + lam_val))
    return g


def simulate(arrival_rates, g_times, cycles=5, saturation_flow=1):
    """Simulate queue lengths and compute total delay (vehicle-seconds)."""
    arrival_sec = np.asarray(arrival_rates) / 60.0
    queues = np.zeros_like(arrival_sec, dtype=int)
    phase_order = list(range(len(arrival_sec)))
    total_delay = 0.0
    for _ in range(cycles):
        for j in phase_order:
            green = int(round(g_times[j]))
            for _ in range(green):
                arrivals = np.random.poisson(arrival_sec)
                queues += arrivals
                dep = min(queues[j], saturation_flow)
                queues[j] -= dep
                total_delay += queues.sum()
    return total_delay


class TrafficApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Traffic Signal Optimization Demo")
        self._build_ui()

    def _build_ui(self):
        frame = ttk.Frame(self.root, padding=10)
        frame.grid(row=0, column=0, sticky="nsew")

        # Arrival rates entry
        ttk.Label(frame, text="Arrival rates (veh/min, comma-separated):").grid(
            row=0, column=0, sticky="w")
        self.arrival_entry = ttk.Entry(frame, width=40)
        self.arrival_entry.grid(row=1, column=0, sticky="ew")

        # Total time entry
        ttk.Label(frame, text="Total effective green time (seconds):").grid(
            row=2, column=0, sticky="w", pady=(10, 0))
        self.total_time_entry = ttk.Entry(frame, width=20)
        self.total_time_entry.grid(row=3, column=0, sticky="w")

        # Buttons
        self.compute_btn = ttk.Button(frame, text="Compute Optimal Times", command=self.compute)
        self.compute_btn.grid(row=4, column=0, pady=(10, 0), sticky="w")
        self.sim_btn = ttk.Button(frame, text="Simulate", command=self.run_simulation)
        self.sim_btn.grid(row=4, column=0, pady=(10, 0), sticky="e")

        # Output area
        self.output = tk.Text(frame, width=60, height=12, wrap="word")
        self.output.grid(row=5, column=0, pady=(10, 0))

        # Configure column weight
        frame.columnconfigure(0, weight=1)

    def parse_inputs(self):
        arrival_text = self.arrival_entry.get().strip()
        total_time_text = self.total_time_entry.get().strip()
        if not arrival_text:
            messagebox.showerror("Input Error", "Please enter arrival rates.")
            return None, None
        try:
            arrival_rates = [float(x) for x in arrival_text.split(',') if x.strip()]
        except Exception:
            messagebox.showerror("Input Error", "Arrival rates must be numbers separated by commas.")
            return None, None
        if not total_time_text:
            messagebox.showerror("Input Error", "Please enter total effective green time.")
            return None, None
        try:
            total_time = float(total_time_text)
        except Exception:
            messagebox.showerror("Input Error", "Total time must be a number.")
            return None, None
        if total_time <= 0:
            messagebox.showerror("Input Error", "Total time must be positive.")
            return None, None
        return arrival_rates, total_time

    def compute(self):
        arrival_rates, total_time = self.parse_inputs()
        if arrival_rates is None:
            return
        n = len(arrival_rates)
        k = np.square(arrival_rates)
        m = np.full(n, 0.1)
        g_opt = compute_optimal_g(k, m, total_time)
        self.output.delete(1.0, tk.END)
        self.output.insert(tk.END, "Optimal green times:\n")
        for i, g in enumerate(g_opt, start=1):
            self.output.insert(tk.END, f"  Intersection {i}: {g:.2f} seconds\n")
        self.output.insert(tk.END, f"Sum of green times: {g_opt.sum():.2f} seconds\n")

    def run_simulation(self):
        arrival_rates, total_time = self.parse_inputs()
        if arrival_rates is None:
            return
        n = len(arrival_rates)
        k = np.square(arrival_rates)
        m = np.full(n, 0.1)
        g_opt = compute_optimal_g(k, m, total_time)
        # Equal splits
        g_equal = np.full(n, total_time / n)
        cycles = 5
        delay_equal = simulate(arrival_rates, g_equal, cycles)
        delay_opt = simulate(arrival_rates, g_opt, cycles)
        improvement = (delay_equal - delay_opt) / delay_equal * 100 if delay_equal > 0 else 0.0
        self.output.delete(1.0, tk.END)
        self.output.insert(tk.END, "Simulation Results (5 cycles):\n")
        self.output.insert(tk.END, f"  Total delay with equal splits: {delay_equal:.0f} vehicle-seconds\n")
        self.output.insert(tk.END, f"  Total delay with optimized timings: {delay_opt:.0f} vehicle-seconds\n")
        self.output.insert(tk.END, f"  Improvement: {improvement:.2f}%\n")
        self.output.insert(tk.END, "\nOptimal green times used:\n")
        for i, g in enumerate(g_opt, start=1):
            self.output.insert(tk.END, f"  Intersection {i}: {g:.2f} seconds\n")


def main():
    root = tk.Tk()
    app = TrafficApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()