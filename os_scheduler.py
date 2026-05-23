import tkinter as tk
from tkinter import ttk, font
import time
import threading

processes = {
    "P1": {"name": "Student Registration",    "priority": 3, "burst": 8,  "color": "#4FC3F7"},
    "P2": {"name": "Database Backup",          "priority": 5, "burst": 12, "color": "#81C784"},
    "P3": {"name": "Attendance Tracker",       "priority": 1, "burst": 6,  "color": "#FF8A65"},
    "P4": {"name": "Report Generation",        "priority": 4, "burst": 7,  "color": "#CE93D8"},
    "P5": {"name": "Security Monitor",         "priority": 2, "burst": 10, "color": "#FFD54F"},
}

QUANTUM = 4
CONTEXT_SWITCH = 1
TOTAL_TIME = 30

def run_scheduler():
    remaining = {p: processes[p]["burst"] for p in processes}
    waiting = {p: 0 for p in processes}
    finish_time = {p: None for p in processes}
    gantt = []
    t = 0
    context_switches = 0
    last_process = None

    while t < TOTAL_TIME:
        ready = [p for p in processes if remaining[p] > 0]
        if not ready:
            break

        ready.sort(key=lambda p: processes[p]["priority"])
        current = ready[0]

        if last_process and last_process != current:
            gantt.append(("CS", t, t + CONTEXT_SWITCH, "#B0BEC5"))
            t += CONTEXT_SWITCH
            context_switches += 1
            if t >= TOTAL_TIME:
                break

        run_time = min(QUANTUM, remaining[current], TOTAL_TIME - t)
        gantt.append((current, t, t + run_time, processes[current]["color"]))
        remaining[current] -= run_time
        t += run_time

        for p in processes:
            if p != current and remaining[p] > 0:
                waiting[p] += run_time

        if remaining[current] == 0 and finish_time[current] is None:
            finish_time[current] = t

        last_process = current

    results = {}
    for p in processes:
        ft = finish_time[p] if finish_time[p] else TOTAL_TIME
        bt = processes[p]["burst"]
        wt = waiting[p]
        tat = ft
        results[p] = {"waiting": wt, "turnaround": tat, "finish": ft}

    avg_wt = sum(results[p]["waiting"] for p in results) / len(results)
    avg_tat = sum(results[p]["turnaround"] for p in results) / len(results)

    return gantt, results, avg_wt, avg_tat, context_switches


class OSSimulator:
    def __init__(self, root):
        self.root = root
        self.root.title("OS Scheduling Simulator — Cloud University System")
        self.root.configure(bg="#0D1117")
        self.root.geometry("1100x780")
        self.root.resizable(True, True)

        self.gantt_data, self.results, self.avg_wt, self.avg_tat, self.ctx_switches = run_scheduler()
        self.anim_index = 0
        self.animating = False

        self.build_ui()

    def build_ui(self):
        header = tk.Frame(self.root, bg="#0D1117")
        header.pack(fill="x", padx=30, pady=(20, 5))

        tk.Label(header, text="Multi-Process Scheduling Simulator",
                 font=("Courier New", 20, "bold"), fg="#58A6FF", bg="#0D1117").pack(anchor="w")
        tk.Label(header, text="Cloud-Based University Management System  •  Preemptive Priority + Round Robin  •  Bahria University",
                 font=("Courier New", 10), fg="#8B949E", bg="#0D1117").pack(anchor="w")

        self.build_process_table()
        self.build_gantt()
        self.build_stats()
        self.build_analysis()

        btn = tk.Button(self.root, text="▶  Animate Gantt Chart", font=("Courier New", 11, "bold"),
                        bg="#238636", fg="white", relief="flat", padx=20, pady=8,
                        cursor="hand2", command=self.start_animation)
        btn.pack(pady=(5, 15))

    def build_process_table(self):
        frame = tk.LabelFrame(self.root, text="  Processes  ", font=("Courier New", 10, "bold"),
                               fg="#58A6FF", bg="#161B22", bd=0, relief="flat")
        frame.pack(fill="x", padx=30, pady=(10, 5))

        headers = ["Process", "Service", "Priority", "Burst (ms)", "Color"]
        col_w = [8, 28, 10, 12, 10]

        hrow = tk.Frame(frame, bg="#21262D")
        hrow.pack(fill="x", padx=2, pady=(2, 0))
        for h, w in zip(headers, col_w):
            tk.Label(hrow, text=h, width=w, font=("Courier New", 9, "bold"),
                     fg="#8B949E", bg="#21262D", anchor="w").pack(side="left", padx=6, pady=4)

        priority_labels = {1: "★★★★★ Highest", 2: "★★★★☆ High", 3: "★★★☆☆ Medium",
                           4: "★★☆☆☆ Low", 5: "★☆☆☆☆ Lowest"}

        for p, info in processes.items():
            row = tk.Frame(frame, bg="#0D1117")
            row.pack(fill="x", padx=2)

            tk.Label(row, text=p, width=col_w[0], font=("Courier New", 9, "bold"),
                     fg=info["color"], bg="#0D1117", anchor="w").pack(side="left", padx=6, pady=3)
            tk.Label(row, text=info["name"], width=col_w[1], font=("Courier New", 9),
                     fg="#C9D1D9", bg="#0D1117", anchor="w").pack(side="left", padx=6)
            tk.Label(row, text=priority_labels[info["priority"]], width=col_w[2]+8,
                     font=("Courier New", 8), fg="#E3B341", bg="#0D1117", anchor="w").pack(side="left", padx=6)
            tk.Label(row, text=str(info["burst"]), width=col_w[3], font=("Courier New", 9),
                     fg="#C9D1D9", bg="#0D1117", anchor="w").pack(side="left", padx=6)
            swatch = tk.Frame(row, bg=info["color"], width=20, height=12)
            swatch.pack(side="left", padx=6)

        tk.Frame(frame, bg="#21262D", height=1).pack(fill="x", pady=(4, 2))

    def build_gantt(self):
        frame = tk.LabelFrame(self.root, text="  Gantt Chart (0 – 30 ms)  ",
                               font=("Courier New", 10, "bold"), fg="#58A6FF",
                               bg="#161B22", bd=0, relief="flat")
        frame.pack(fill="x", padx=30, pady=5)

        self.gantt_canvas = tk.Canvas(frame, height=90, bg="#0D1117", highlightthickness=0)
        self.gantt_canvas.pack(fill="x", padx=10, pady=10)
        self.draw_gantt(full=True)

    def draw_gantt(self, full=False, up_to=None):
        c = self.gantt_canvas
        c.delete("all")
        width = self.root.winfo_width() - 80
        if width < 200:
            width = 1020

        scale = width / TOTAL_TIME
        bar_y, bar_h = 20, 36

        data = self.gantt_data if full else self.gantt_data[:up_to]

        for seg in data:
            label, start, end, color = seg
            x1 = start * scale
            x2 = end * scale
            c.create_rectangle(x1, bar_y, x2, bar_y + bar_h,
                                fill=color, outline="#0D1117", width=1)
            if x2 - x1 > 18:
                txt_color = "#0D1117" if color != "#B0BEC5" else "#555"
                c.create_text((x1 + x2) / 2, bar_y + bar_h / 2,
                              text=label, font=("Courier New", 8, "bold"), fill=txt_color)

        for ms in range(0, TOTAL_TIME + 1, 2):
            x = ms * scale
            c.create_line(x, bar_y + bar_h, x, bar_y + bar_h + 6, fill="#30363D")
            c.create_text(x, bar_y + bar_h + 15, text=str(ms),
                          font=("Courier New", 7), fill="#8B949E")

        c.create_text(10, bar_y - 10, text="CPU →", font=("Courier New", 8), fill="#58A6FF", anchor="w")

    def start_animation(self):
        if self.animating:
            return
        self.animating = True
        self.anim_index = 0
        self.animate_step()

    def animate_step(self):
        if self.anim_index <= len(self.gantt_data):
            self.draw_gantt(full=False, up_to=self.anim_index)
            self.anim_index += 1
            self.root.after(220, self.animate_step)
        else:
            self.animating = False

    def build_stats(self):
        frame = tk.Frame(self.root, bg="#0D1117")
        frame.pack(fill="x", padx=30, pady=5)

        left = tk.LabelFrame(frame, text="  Per-Process Results  ", font=("Courier New", 10, "bold"),
                              fg="#58A6FF", bg="#161B22", bd=0)
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))

        headers = ["Process", "Waiting (ms)", "Turnaround (ms)"]
        hrow = tk.Frame(left, bg="#21262D")
        hrow.pack(fill="x", padx=2, pady=(2, 0))
        for h in headers:
            tk.Label(hrow, text=h, width=16, font=("Courier New", 9, "bold"),
                     fg="#8B949E", bg="#21262D", anchor="w").pack(side="left", padx=8, pady=4)

        for p, r in self.results.items():
            row = tk.Frame(left, bg="#0D1117")
            row.pack(fill="x", padx=2)
            tk.Label(row, text=p, width=16, font=("Courier New", 9, "bold"),
                     fg=processes[p]["color"], bg="#0D1117", anchor="w").pack(side="left", padx=8, pady=3)
            tk.Label(row, text=str(r["waiting"]), width=16, font=("Courier New", 9),
                     fg="#C9D1D9", bg="#0D1117", anchor="w").pack(side="left", padx=8)
            tk.Label(row, text=str(r["turnaround"]), width=16, font=("Courier New", 9),
                     fg="#C9D1D9", bg="#0D1117", anchor="w").pack(side="left", padx=8)

        right = tk.LabelFrame(frame, text="  Summary  ", font=("Courier New", 10, "bold"),
                               fg="#58A6FF", bg="#161B22", bd=0)
        right.pack(side="left", fill="both", padx=(8, 0))

        stats = [
            ("Avg Waiting Time",    f"{self.avg_wt:.1f} ms",    "#FF8A65"),
            ("Avg Turnaround Time", f"{self.avg_tat:.1f} ms",   "#4FC3F7"),
            ("Context Switches",    str(self.ctx_switches),      "#FFD54F"),
            ("Time Quantum",        f"{QUANTUM} ms",             "#81C784"),
            ("Context Switch Cost", f"{CONTEXT_SWITCH} ms",     "#CE93D8"),
        ]

        for label, value, color in stats:
            row = tk.Frame(right, bg="#0D1117")
            row.pack(fill="x", padx=10, pady=3)
            tk.Label(row, text=label, font=("Courier New", 9), fg="#8B949E",
                     bg="#0D1117", width=22, anchor="w").pack(side="left")
            tk.Label(row, text=value, font=("Courier New", 10, "bold"),
                     fg=color, bg="#0D1117").pack(side="left")

    def build_analysis(self):
        nb = ttk.Notebook(self.root)
        nb.pack(fill="both", expand=True, padx=30, pady=(5, 10))

        style = ttk.Style()
        style.configure("TNotebook", background="#0D1117", borderwidth=0)
        style.configure("TNotebook.Tab", background="#161B22", foreground="#8B949E",
                        padding=[12, 5], font=("Courier New", 9))
        style.map("TNotebook.Tab", background=[("selected", "#21262D")],
                  foreground=[("selected", "#58A6FF")])

        tabs = [
            ("Kernel Type",        self.tab_kernel()),
            ("Kernel Threads",     self.tab_threads()),
            ("Bottlenecks",        self.tab_bottlenecks()),
            ("Critical Thinking",  self.tab_critical()),
        ]

        for title, content in tabs:
            frame = tk.Frame(nb, bg="#161B22")
            nb.add(frame, text=f"  {title}  ")

            text = tk.Text(frame, bg="#0D1117", fg="#C9D1D9", font=("Courier New", 9),
                           wrap="word", relief="flat", padx=14, pady=10,
                           insertbackground="#58A6FF", selectbackground="#264F78")
            text.pack(fill="both", expand=True)

            self.apply_text(text, content)
            text.config(state="disabled")

    def apply_text(self, widget, content):
        widget.tag_configure("heading", foreground="#58A6FF", font=("Courier New", 10, "bold"))
        widget.tag_configure("sub",     foreground="#E3B341", font=("Courier New", 9, "bold"))
        widget.tag_configure("body",    foreground="#C9D1D9", font=("Courier New", 9))
        widget.tag_configure("green",   foreground="#81C784", font=("Courier New", 9, "bold"))
        widget.tag_configure("orange",  foreground="#FF8A65", font=("Courier New", 9, "bold"))

        for line_type, text in content:
            widget.insert("end", text + "\n", line_type)

    def tab_kernel(self):
        return [
            ("heading", "B.4 — Kernel Architecture Identification"),
            ("body",    ""),
            ("sub",     "Verdict: Hybrid Kernel"),
            ("body",    ""),
            ("body",    "This system most likely runs on a Hybrid Kernel — a design that combines the"),
            ("body",    "performance advantages of a monolithic kernel with the modularity of a microkernel."),
            ("body",    ""),
            ("sub",     "Why not Monolithic?"),
            ("body",    "A pure monolithic kernel runs all OS services in a single address space. While fast,"),
            ("body",    "it offers poor fault isolation. If the security daemon (P5) or backup service (P2)"),
            ("body",    "crashes, the entire OS is at risk — which is unacceptable in a university management system."),
            ("body",    ""),
            ("sub",     "Why not Microkernel?"),
            ("body",    "A microkernel moves most services to user space. This is highly modular but introduces"),
            ("body",    "significant IPC overhead, especially problematic for real-time tasks like P3 (Attendance"),
            ("body",    "Tracker) where latency must be minimal."),
            ("body",    ""),
            ("sub",     "Why Hybrid?"),
            ("body",    "Hybrid kernels (like Windows NT or macOS XNU) keep performance-critical services in kernel"),
            ("body",    "space while running other modules separately. This fits our scenario perfectly:"),
            ("body",    "  • P3's real-time scheduling stays in kernel space for speed"),
            ("body",    "  • P2 and P4 (backup, reports) benefit from isolated memory protection"),
            ("body",    "  • Kernel-level threads are natively supported — a key hybrid kernel feature"),
        ]

    def tab_threads(self):
        return [
            ("heading", "B.5 — Kernel-Level Threads vs User-Level Threads"),
            ("body",    ""),
            ("sub",     "What changes with Kernel-Level Threads (KLT)?"),
            ("body",    ""),
            ("green",   "True Parallelism:"),
            ("body",    "  KLTs are scheduled directly by the OS kernel across all available CPU cores."),
            ("body",    "  User-level threads (ULT) are managed by a runtime library; one blocking call"),
            ("body",    "  freezes the entire process. With KLTs, if P2's database I/O blocks, other"),
            ("body",    "  threads inside P2 can continue — or the CPU immediately switches to P3."),
            ("body",    ""),
            ("green",   "Better Scheduling Decisions:"),
            ("body",    "  The kernel sees all threads and applies priority scheduling globally. P3's"),
            ("body",    "  attendance threads always preempt lower-priority work regardless of which"),
            ("body",    "  process they belong to."),
            ("body",    ""),
            ("green",   "I/O Overlap:"),
            ("body",    "  P2 (I/O intensive) can have one thread blocked on disk while its other threads"),
            ("body",    "  remain in the ready queue. ULTs cannot achieve this without complex async code."),
            ("body",    ""),
            ("orange",  "Trade-off:"),
            ("body",    "  KLT creation and context switching is more expensive than ULT. However, for a"),
            ("body",    "  multiprocessing university system handling 5 concurrent services, the performance"),
            ("body",    "  gains far outweigh this cost."),
        ]

    def tab_bottlenecks(self):
        return [
            ("heading", "C.6 & C.7 — Bottleneck Analysis & Improvements"),
            ("body",    ""),
            ("sub",     "Bottleneck 1 — Context Switch Overhead"),
            ("body",    "  With a 1 ms context switch cost and multiple priority levels, the CPU spends"),
            ("body",    "  a measurable portion of 30 ms simply switching between processes rather than"),
            ("body",    "  doing real work. P2 and P4 suffer the most, waiting behind higher-priority"),
            ("body",    "  processes repeatedly."),
            ("body",    ""),
            ("sub",     "Bottleneck 2 — P2 Starvation Risk"),
            ("body",    "  P2 (Database Backup) has the lowest priority. In a system where P3 and P5"),
            ("body",    "  run continuously, P2 may barely get CPU time within the first 30 ms. Over"),
            ("body",    "  extended periods, this becomes severe starvation — critical backups get delayed."),
            ("body",    ""),
            ("sub",     "Improvement 1 — Aging Mechanism"),
            ("body",    "  Gradually increase the priority of a process the longer it waits. After P2 waits"),
            ("body",    "  beyond a threshold (e.g., 15 ms), bump its priority temporarily. This eliminates"),
            ("body",    "  starvation without permanently changing the scheduling hierarchy."),
            ("body",    ""),
            ("sub",     "Improvement 2 — Increase Time Quantum for I/O Bound Processes"),
            ("body",    "  Assign a larger time quantum (8–10 ms) to P2 when it gets CPU access. Since P2"),
            ("body",    "  is I/O intensive, it rarely uses its full quantum anyway — but giving it more time"),
            ("body",    "  per slot reduces the frequency of context switches overall, improving throughput."),
        ]

    def tab_critical(self):
        return [
            ("heading", "D.8 — Critical Thinking: P3 Becomes CPU-Intensive"),
            ("body",    ""),
            ("body",    "Currently P3 (Attendance Tracker) is interactive — it has short CPU bursts and"),
            ("body",    "frequently blocks on I/O (network, database checks). If it becomes CPU-intensive:"),
            ("body",    ""),
            ("sub",     "Scheduling Fairness ↓"),
            ("body",    "  P3 holds the highest priority (level 1). If it now uses its full time quantum"),
            ("body",    "  continuously instead of voluntarily yielding, every other process gets starved."),
            ("body",    "  P1, P4, and P2 barely touch the CPU. Round-Robin among equals no longer helps"),
            ("body",    "  because P3 has no equals — it always wins preemption."),
            ("body",    ""),
            ("sub",     "System Responsiveness ↓↓"),
            ("body",    "  This is the most serious impact. Real-time attendance tracking was designed to"),
            ("body",    "  be responsive (quick I/O, fast returns). Once it becomes CPU-bound, it monopolizes"),
            ("body",    "  the CPU. User-facing services like student registration (P1) start lagging."),
            ("body",    "  The system feels unresponsive even though the CPU is at 100% utilization."),
            ("body",    ""),
            ("sub",     "Overall Throughput — Mixed Effect"),
            ("body",    "  Raw CPU utilization increases (less idle time), so throughput in terms of"),
            ("body",    "  instructions executed goes up. But meaningful throughput — completing diverse"),
            ("body",    "  tasks across all 5 services — drops significantly. Backup jobs (P2) and"),
            ("body",    "  reports (P4) fall far behind schedule."),
            ("body",    ""),
            ("orange",  "Recommendation:"),
            ("body",    "  Detect CPU-intensive behavior via process profiling and dynamically reassign"),
            ("body",    "  P3 to a lower priority tier, or apply rate-limiting to prevent monopolization."),
        ]


def main():
    root = tk.Tk()
    app = OSSimulator(root)
    root.mainloop()

main()
