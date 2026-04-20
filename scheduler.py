class Process:
    def __init__(self, pid, arrival_time, burst_time):
        self.pid = pid
        self.arrival_time = arrival_time
        self.burst_time = burst_time
        self.remaining_burst = burst_time
        
        # Scheduling metrics
        self.start_time = -1
        self.completion_time = -1
        self.waiting_time = 0
        self.turnaround_time = 0
        self.response_time = -1
        
        # Adaptive RR specifics
        self.quantum = 10 # Default initial quantum
        
    def reset(self):
        self.remaining_burst = self.burst_time
        self.start_time = -1
        self.completion_time = -1
        self.waiting_time = 0
        self.turnaround_time = 0
        self.response_time = -1
        self.quantum = 10


class SchedulerLog:
    def __init__(self, start_time, end_time, pid, quantum_used):
        self.start_time = start_time
        self.end_time = end_time
        self.pid = pid
        self.duration = end_time - start_time
        self.quantum_used = quantum_used


def run_scheduler(processes, scheduler_type="classic", fixed_quantum=10, alpha=0.5, q_min=2, q_max=20):
    # Reset processes
    for p in processes:
        p.reset()
        if scheduler_type == "classic":
            p.quantum = fixed_quantum
            
    processes.sort(key=lambda x: x.arrival_time)
    
    time = 0
    ready_queue = []
    completed_processes = []
    logs = []
    
    proc_idx = 0
    n = len(processes)
    
    context_switches = 0
    
    while completed_processes != n:
        # Arrival of new processes
        while proc_idx < n and processes[proc_idx].arrival_time <= time:
            ready_queue.append(processes[proc_idx])
            proc_idx += 1
            
        if not ready_queue:
            time += 1
            continue
            
        # Dequeue the next process
        current_proc = ready_queue.pop(0)
        
        if current_proc.start_time == -1:
            current_proc.start_time = time
            current_proc.response_time = time - current_proc.arrival_time
            
        # Determine execution time
        quantum = current_proc.quantum if scheduler_type == "adaptive" else fixed_quantum
        exec_time = min(current_proc.remaining_burst, quantum)
        
        # Execute
        start_exec = time
        time += exec_time
        current_proc.remaining_burst -= exec_time
        
        logs.append(SchedulerLog(start_exec, time, current_proc.pid, quantum))
        
        # Arrival of new processes during execution
        while proc_idx < n and processes[proc_idx].arrival_time <= time:
            ready_queue.append(processes[proc_idx])
            proc_idx += 1
            
        if current_proc.remaining_burst > 0:
            if scheduler_type == "adaptive":
                # Adaptive formula: new_quantum = alpha * used_burst + (1 - alpha) * old_quantum
                # If a process exhausted its quantum, we consider its 'burst' request was higher.
                # A simple adaptation is to increase quantum if it was exhausted, decrease if it yielded early.
                # But sticking to plan: alpha * exec_time + (1 - alpha) * old_quantum
                new_q = int(alpha * exec_time + (1 - alpha) * current_proc.quantum)
                # But to make it expand when needed, if it exhausted quantum, let's bump it
                if exec_time == quantum:
                    new_q = int(quantum * 1.5) # Expand aggressively if CPU bound
                else: # I/O bound or finished early
                    new_q = int(alpha * exec_time + (1 - alpha) * current_proc.quantum)
                
                current_proc.quantum = max(q_min, min(q_max, new_q))

            context_switches += 1
            ready_queue.append(current_proc)
        else:
            current_proc.completion_time = time
            current_proc.turnaround_time = current_proc.completion_time - current_proc.arrival_time
            current_proc.waiting_time = current_proc.turnaround_time - current_proc.burst_time
            completed_processes_count = len(completed_processes) + 1
            completed_processes.append(current_proc)
            
            if len(completed_processes) == n:
                break
                
            context_switches += 1
            
    avg_waiting_time = sum(p.waiting_time for p in processes) / n
    avg_turnaround_time = sum(p.turnaround_time for p in processes) / n
    
    return {
        "processes": processes,
        "logs": logs,
        "avg_wt": avg_waiting_time,
        "avg_tat": avg_turnaround_time,
        "context_switches": context_switches,
        "type": scheduler_type
    }
