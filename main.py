import copy
import random
from scheduler import Process, run_scheduler
from visualizer import plot_metrics, plot_gantt

def generate_processes(n, workload_type):
    processes = []
    
    for i in range(1, n + 1):
        arrival_time = random.randint(0, 10)
        
        if workload_type == "cpu-bound":
            burst_time = random.randint(30, 80)
        elif workload_type == "io-bound":
            burst_time = random.randint(5, 15)
        else: # mixed
            burst_time = random.choice([random.randint(5, 15), random.randint(30, 80)])
            
        processes.append(Process(pid=i, arrival_time=arrival_time, burst_time=burst_time))
        
    return processes

def run_simulation(workload_type, n_processes=8):
    print(f"\n--- Simulation: {workload_type.upper()} Workload ---")
    
    processes = generate_processes(n_processes, workload_type)
    
    print("\nProcesses Generated:")
    print("PID\tArrival\tBurst")
    for p in sorted(processes, key=lambda x: x.arrival_time):
        print(f"{p.pid}\t{p.arrival_time}\t{p.burst_time}")
        
    # We must operate on deep copies to avoid modifying the original list unintentionally
    # between iterations, though run_scheduler calls reset(). Copying is safer.
    
    # 1. Classic Small Q
    procs_small = copy.deepcopy(processes)
    res_small = run_scheduler(procs_small, scheduler_type="classic", fixed_quantum=4)
    print(f"\n[Classic Small Q] WT: {res_small['avg_wt']:.2f}, TAT: {res_small['avg_tat']:.2f}, CS: {res_small['context_switches']}")
    
    # 2. Classic Large Q
    procs_large = copy.deepcopy(processes)
    res_large = run_scheduler(procs_large, scheduler_type="classic", fixed_quantum=20)
    print(f"[Classic Large Q] WT: {res_large['avg_wt']:.2f}, TAT: {res_large['avg_tat']:.2f}, CS: {res_large['context_switches']}")
    
    # 3. Adaptive
    procs_adaptive = copy.deepcopy(processes)
    res_adaptive = run_scheduler(procs_adaptive, scheduler_type="adaptive", alpha=0.5, q_min=4, q_max=20)
    print(f"[Adaptive RR]     WT: {res_adaptive['avg_wt']:.2f}, TAT: {res_adaptive['avg_tat']:.2f}, CS: {res_adaptive['context_switches']}")
    
    return [res_small, res_large, res_adaptive]


if __name__ == "__main__":
    # Ensure matplotlib doesn't block the next workload output if run continuously.
    # We will simulate all three workloads one by one, showing metrics.
    # We will show the Gantt chart for the mixed workload.
    
    random.seed(42) # For reproducible results
    
    print("Welcome to the Adaptive Round Robin Scheduler Simulation.")
    
    res_cpu = run_simulation("cpu-bound")
    res_io = run_simulation("io-bound")
    res_mixed = run_simulation("mixed", n_processes=6) # 6 processes for clean gantt
    
    print("\nVisualizing Mixed Workload Metrics...")
    plot_metrics(res_mixed)
    
    print("\nVisualizing Adaptive Gantt Chart for Mixed Workload...")
    # res_mixed[2] is the adaptive result
    plot_gantt(res_mixed[2])
