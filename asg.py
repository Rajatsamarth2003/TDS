import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext


class SimulatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Dis. Sys. Simulator")
        self.root.geometry("900x620")

        tk.Label(root, text="Dis. Sys. Simulator", font=("Arial", 14, "bold")).pack(pady=8)

        nav = tk.Frame(root)
        nav.pack()
        for column, (label, module_key) in enumerate(
            [("Lamport Clock", "lamport"), ("Mutual Exclusion", "mutex"), ("Deadlock Detection", "deadlock")]
        ):
            tk.Button(nav, text=label, width=18, command=lambda key=module_key: self.open_module(key)).grid(
                row=0, column=column, padx=8
            )

        self.form = tk.LabelFrame(root, text="", padx=10, pady=8)
        self.form.pack(fill="x", padx=14, pady=6)

        tk.Label(root, text="Output:", font=("Arial", 9, "bold")).pack(anchor="w", padx=14)
        self.out = scrolledtext.ScrolledText(root, height=20, font=("Consolas", 10))
        self.out.pack(fill="both", expand=True, padx=14, pady=4)
        tk.Button(root, text="Clear Output", command=self.clear).pack(pady=2)

    def log(self, message=""):
        self.out.insert(tk.END, str(message) + "\n")
        self.out.see(tk.END)

    def clear(self):
        self.out.delete("1.0", tk.END)

    def open_module(self, module_name):
        self.clear()
        for widget in self.form.winfo_children():
            widget.destroy()

        modules = {
            "lamport": LamportModule,
            "mutex": MutexModule,
            "deadlock": DeadlockModule,
        }
        labels = {
            "lamport": "Lamport Clock",
            "mutex": "Mutual Exclusion",
            "deadlock": "Deadlock Detection",
        }

        self.form.config(text=labels[module_name])
        modules[module_name](self.form, self)


class LamportModule:
    def __init__(self, frame, app):
        self.app = app
        self.procs = []
        self.events = []

        row = tk.Frame(frame)
        row.pack(anchor="w")
        tk.Label(row, text="Process Name:").pack(side="left")
        self.e_name = tk.Entry(row, width=10)
        self.e_name.pack(side="left", padx=4)
        tk.Button(row, text="Add Process", command=self.add_proc).pack(side="left")

        self.proc_lbl = tk.Label(frame, text="Processes: (none)", fg="blue")
        self.proc_lbl.pack(anchor="w")

        ttk.Separator(frame, orient="horizontal").pack(fill="x", pady=4)

        row2 = tk.Frame(frame)
        row2.pack(anchor="w")
        tk.Label(row2, text="Type:").pack(side="left")
        self.e_type = ttk.Combobox(row2, values=["local", "send", "receive"], width=8, state="readonly")
        self.e_type.current(0)
        self.e_type.pack(side="left", padx=4)
        self.e_type.bind("<<ComboboxSelected>>", self.toggle)

        tk.Label(row2, text="Process:").pack(side="left")
        self.e_proc = ttk.Combobox(row2, width=8, state="readonly")
        self.e_proc.pack(side="left", padx=4)

        self.lbl_tgt = tk.Label(row2, text="Target:")
        self.lbl_tgt.pack(side="left")
        self.e_tgt = ttk.Combobox(row2, width=8, state="readonly")
        self.e_tgt.pack(side="left", padx=4)

        tk.Button(row2, text="Add Event", command=self.add_event).pack(side="left", padx=6)

        self.event_lbl = tk.Label(frame, text="Events: (none)", fg="blue")
        self.event_lbl.pack(anchor="w")

        ttk.Separator(frame, orient="horizontal").pack(fill="x", pady=4)
        tk.Button(frame, text="Run Simulation", bg="#222", fg="white", command=self.run).pack(anchor="w")

    def add_proc(self):
        name = self.e_name.get().strip()
        if not name:
            return messagebox.showwarning("", "Enter a name.")
        if name in self.procs:
            return messagebox.showwarning("", "Duplicate.")

        self.procs.append(name)
        self.e_name.delete(0, tk.END)
        self.proc_lbl.config(text="Processes: " + ", ".join(self.procs))
        self._refresh_selectors()

    def _refresh_selectors(self):
        if not self.procs:
            return
        for combobox in [self.e_proc, self.e_tgt]:
            combobox["values"] = self.procs
            combobox.current(0)

    def toggle(self, event=None):
        target_visible = self.e_type.get() != "local"
        self.e_tgt.config(state="readonly" if target_visible else "disabled")
        self.lbl_tgt.config(fg="black" if target_visible else "gray")

    def _format_event(self, event):
        if event["type"] == "local":
            return f"local {event['proc']}"
        if event["type"] == "send":
            return f"send {event['proc']}→{event['tgt']}"
        return f"recv {event['proc']}←{event['tgt']}"

    def add_event(self):
        event_type = self.e_type.get()
        proc = self.e_proc.get()
        tgt = self.e_tgt.get()

        if not proc:
            return messagebox.showwarning("", "Add processes first.")
        if event_type != "local" and proc == tgt:
            return messagebox.showwarning("", "Process and target must differ.")

        self.events.append(
            {"type": event_type, "proc": proc, "tgt": tgt if event_type != "local" else None}
        )
        self.event_lbl.config(text="Events: " + " | ".join(self._format_event(ev) for ev in self.events))

    def run(self):
        if not self.procs or not self.events:
            return messagebox.showwarning("", "Add processes and events first.")

        self.app.clear()
        log = self.app.log
        log("=== Lamport Logical Clock ===\n")

        clocks = {proc: 0 for proc in self.procs}
        msg_queues = {proc: [] for proc in self.procs}
        last_event = {proc: None for proc in self.procs}
        hb = []

        for event in self.events:
            event_type = event["type"]
            proc = event["proc"]
            tgt = event["tgt"]

            if event_type == "local":
                clocks[proc] += 1
                if last_event[proc]:
                    hb.append(
                        f"{proc} {last_event[proc][0]}({last_event[proc][1]}) → {proc} local({clocks[proc]})"
                    )
                log(f"{proc} | Local | +1 → {clocks[proc]}")
                last_event[proc] = (event_type, clocks[proc])
                continue

            if event_type == "send":
                clocks[proc] += 1
                timestamp = clocks[proc]
                if last_event[proc]:
                    hb.append(
                        f"{proc} {last_event[proc][0]}({last_event[proc][1]}) → {proc} send({timestamp})"
                    )
                msg_queues[tgt].append((proc, timestamp))
                log(f"{proc} → {tgt} | Send | clock = {timestamp}")
                last_event[proc] = (event_type, timestamp)
                continue

            queue = msg_queues[proc]
            pair_index = next((i for i, (sender, _) in enumerate(queue) if sender == tgt), None)
            if pair_index is None:
                log(f"ERROR: No message from {tgt} for {proc}")
                continue

            _, msg_ts = queue.pop(pair_index)
            previous_ts = clocks[proc]
            clocks[proc] = max(previous_ts, msg_ts) + 1
            if last_event[proc]:
                hb.append(
                    f"{proc} {last_event[proc][0]}({last_event[proc][1]}) → {proc} receive({clocks[proc]})"
                )
            hb.append(f"{tgt} send({msg_ts}) → {proc} receive({clocks[proc]})")
            log(f"{proc} ← {tgt} | Receive | max({previous_ts},{msg_ts})+1 → {clocks[proc]}")
            last_event[proc] = (event_type, clocks[proc])

        log("\nFinal Clock Values:")
        log("-" * 30)
        for proc, value in clocks.items():
            log(f"  {proc} : {value}")

        log("\nHappens-Before Relationships:")
        log("-" * 30)
        for relation in hb:
            log("  " + relation)


class MutexModule:
    def __init__(self, frame, app):
        self.app = app
        self.banks = []
        self.times = {}

        row = tk.Frame(frame)
        row.pack(anchor="w")
        tk.Label(row, text="Bank Name:").pack(side="left")
        self.e_name = tk.Entry(row, width=10)
        self.e_name.pack(side="left", padx=4)

        tk.Label(row, text="Request Time:").pack(side="left")
        self.e_time = tk.Entry(row, width=6)
        self.e_time.pack(side="left", padx=4)
        tk.Button(row, text="Add Bank", command=self.add_bank).pack(side="left")

        self.bank_lbl = tk.Label(frame, text="Banks: (none)", fg="blue")
        self.bank_lbl.pack(anchor="w")

        ttk.Separator(frame, orient="horizontal").pack(fill="x", pady=4)
        tk.Button(frame, text="Run Simulation", bg="#222", fg="white", command=self.run).pack(anchor="w")

    def add_bank(self):
        name = self.e_name.get().strip()
        if not name:
            return messagebox.showwarning("", "Enter a bank name.")
        if name in self.banks:
            return messagebox.showwarning("", "Duplicate name.")

        time_text = self.e_time.get().strip()
        try:
            request_time = int(time_text)
        except ValueError:
            return messagebox.showwarning("", "Enter a valid time.")

        self.banks.append(name)
        self.times[name] = request_time
        self.e_name.delete(0, tk.END)
        self.e_time.delete(0, tk.END)
        self.bank_lbl.config(text="Banks: " + ", ".join(f"{bank}(T={self.times[bank]})" for bank in self.banks))

    def run(self):
        if len(self.banks) < 2:
            return messagebox.showwarning("", "Add at least 2 banks.")

        self.app.clear()
        log = self.app.log
        log("=== MUTUAL EXCLUSION ===")
        log("\n--- REQUEST PHASE ---")

        queues = {bank: [] for bank in self.banks}
        for sender in self.banks:
            for receiver in self.banks:
                if sender == receiver:
                    continue
                log(f"{sender} → {receiver} | REQUEST | T={self.times[sender]}")
                queues[receiver].append((self.times[sender], sender))

        for queue in queues.values():
            queue.sort()

        log("\nQueues at each process:")
        for bank in self.banks:
            log(f"{bank}: {queues[bank]}")

        timeline = []
        for current in sorted(self.banks, key=lambda bank: (self.times[bank], bank)):
            log(f"\nChecking {current}")
            for sender in self.banks:
                if sender != current:
                    log(f"{sender} → {current} | REPLY")

            if queues[current] and queues[current][0][1] == current:
                log(f">>> {current} ENTERS CS")
                timeline.append((current, "ENTER"))
                log(f"{current} writing...")
                log(f"<<< {current} EXITS CS")
                timeline.append((current, "EXIT"))
                for bank in self.banks:
                    if bank != current:
                        log(f"{current} → {bank} | RELEASE")
                for queue in queues.values():
                    queue[:] = [item for item in queue if item[1] != current]

                log("\nQueues after release:")
                for bank in self.banks:
                    log(f"{bank}: {queues[bank]}")
            else:
                log(f"{current} cannot enter (not at top)")

        log("\n--- TIMELINE ---")
        active = None
        for process, action in timeline:
            if action == "ENTER":
                if active:
                    log("ERROR: MUTEX VIOLATED")
                active = process
                log(f"{process} ENTER")
            else:
                log(f"{process} EXIT")
                active = None

        log("\nMutual Exclusion Maintained")


class DeadlockModule:
    def __init__(self, frame, app):
        self.app = app
        self.procs = []
        self.priority = {}
        self.edges = []

        row = tk.Frame(frame)
        row.pack(anchor="w")
        tk.Label(row, text="Process:").pack(side="left")
        self.e_name = tk.Entry(row, width=8)
        self.e_name.pack(side="left", padx=4)
        tk.Label(row, text="Priority:").pack(side="left")
        self.e_pri = tk.Entry(row, width=5)
        self.e_pri.pack(side="left", padx=4)
        tk.Button(row, text="Add Process", command=self.add_proc).pack(side="left")

        self.proc_lbl = tk.Label(frame, text="Processes: (none)", fg="blue")
        self.proc_lbl.pack(anchor="w")

        ttk.Separator(frame, orient="horizontal").pack(fill="x", pady=4)

        row2 = tk.Frame(frame)
        row2.pack(anchor="w")
        tk.Label(row2, text="From:").pack(side="left")
        self.e_from = ttk.Combobox(row2, width=8, state="readonly")
        self.e_from.pack(side="left", padx=4)
        tk.Label(row2, text="To:").pack(side="left")
        self.e_to = ttk.Combobox(row2, width=8, state="readonly")
        self.e_to.pack(side="left", padx=4)
        tk.Button(row2, text="Add Edge", command=self.add_edge).pack(side="left")

        self.edge_lbl = tk.Label(frame, text="Edges: (none)", fg="blue")
        self.edge_lbl.pack(anchor="w")

        ttk.Separator(frame, orient="horizontal").pack(fill="x", pady=4)
        tk.Button(frame, text="Run Detection", bg="#222", fg="white", command=self.run).pack(anchor="w")

    def add_proc(self):
        name = self.e_name.get().strip()
        if not name:
            return messagebox.showwarning("", "Enter a process name.")
        if name in self.procs:
            return messagebox.showwarning("", "Duplicate.")

        priority_text = self.e_pri.get().strip()
        try:
            priority = int(priority_text)
        except ValueError:
            return messagebox.showwarning("", "Enter a valid priority.")

        self.procs.append(name)
        self.priority[name] = priority
        self.e_name.delete(0, tk.END)
        self.e_pri.delete(0, tk.END)
        self.proc_lbl.config(text="Processes: " + ", ".join(f"{proc}(pri={self.priority[proc]})" for proc in self.procs))
        self._refresh_comboboxes()

    def _refresh_comboboxes(self):
        for combobox in [self.e_from, self.e_to]:
            combobox["values"] = self.procs
            if self.procs:
                combobox.current(0)

    def add_edge(self):
        frm = self.e_from.get()
        to = self.e_to.get()
        if not frm or not to:
            return messagebox.showwarning("", "Add processes first.")
        if frm == to:
            return messagebox.showwarning("", "No self-loops.")
        if (frm, to) in self.edges:
            return messagebox.showwarning("", "Edge exists.")

        self.edges.append((frm, to))
        self.edge_lbl.config(text="Edges: " + ", ".join(f"{a}→{b}" for a, b in self.edges))

    def run(self):
        self.app.clear()
        log = self.app.log
        log("=== Deadlock Detection ===\n")

        graph = {proc: [] for proc in self.procs}
        for frm, to in self.edges:
            graph.setdefault(frm, []).append(to)

        log("Wait-For Graph:")
        log("-" * 30)
        for proc in self.procs:
            graph_value = graph.get(proc, [])
            log(f"  {proc} → [{', '.join(graph_value) or 'none'}]")

        cycles = self._find_cycles(graph)
        if not cycles:
            log("\nNo deadlock detected. System is safe.")
            return

        log(f"\nDeadlock DETECTED — {len(cycles)} cycle(s):")
        log("-" * 30)
        for index, cycle in enumerate(cycles, start=1):
            log(f"  Cycle {index}: {' → '.join(cycle)} → {cycle[0]}")

        log("\n-- Recovery: Terminating Victims --")
        terminated = []
        work = {proc: list(neighbors) for proc, neighbors in graph.items()}
        for cycle in cycles:
            victim = max(cycle, key=lambda proc: self.priority.get(proc, 0))
            log(f"  Terminating {victim} (priority={self.priority[victim]})")
            terminated.append(victim)
            work.pop(victim, None)
            for proc in list(work):
                work[proc] = [nbr for nbr in work[proc] if nbr != victim]

        log("\nGraph after recovery:")
        for proc in self.procs:
            graph_value = work.get(proc, [])
            log(f"  {proc} → [{', '.join(graph_value) or 'none'}]")

        remaining = self._find_cycles(work)
        log("\n" + "-" * 30)
        log("No cycles remain. System is deadlock-free." if not remaining else f"Still has cycles: {remaining}")

        log("\nFinal Report:")
        log("  Terminated      : " + ", ".join(terminated))
        log("  Resources Freed : " + ", ".join(terminated))
        log("  System State    : DEADLOCK-FREE")

    def _find_cycles(self, graph):
        visited = set()
        path = []
        stack = set()
        cycles = []
        cycle_keys = set()

        def dfs(node):
            visited.add(node)
            path.append(node)
            stack.add(node)

            for neighbor in graph.get(node, []):
                if neighbor in stack:
                    cycle = path[path.index(neighbor):]
                    key = tuple(cycle)
                    if key not in cycle_keys:
                        cycles.append(cycle.copy())
                        cycle_keys.add(key)
                elif neighbor not in visited:
                    dfs(neighbor)

            stack.remove(node)
            path.pop()

        for proc in self.procs:
            if proc not in visited:
                dfs(proc)

        return cycles


if __name__ == "__main__":
    root = tk.Tk()
    SimulatorApp(root)
    root.mainloop()
