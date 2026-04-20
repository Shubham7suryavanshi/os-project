import matplotlib.pyplot as plt
import numpy as np

def plot_metrics(results):
    """
    results: List of result dictionaries from run_scheduler
    """
    labels = ["Classic (Small Q)", "Classic (Large Q)", "Adaptive"]
    
    avg_wt = [res["avg_wt"] for res in results]
    avg_tat = [res["avg_tat"] for res in results]
    context_switches = [res["context_switches"] for res in results]
    
    x = np.arange(len(labels))
    width = 0.35
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    # Plot Waiting and Turnaround Time
    rects1 = axes[0].bar(x - width/2, avg_wt, width, label='Avg Waiting Time')
    rects2 = axes[0].bar(x + width/2, avg_tat, width, label='Avg Turnaround Time')
    
    axes[0].set_ylabel('Time Units')
    axes[0].set_title('Waiting and Turnaround Time Comparison')
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(labels)
    axes[0].legend()
    axes[0].grid(axis='y', linestyle='--', alpha=0.7)
    
    # Plot Context Switches
    axes[1].bar(x, context_switches, color=['#1f77b4', '#ff7f0e', '#2ca02c'])
    axes[1].set_ylabel('Number of Switches')
    axes[1].set_title('Context Switches Comparison')
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(labels)
    axes[1].grid(axis='y', linestyle='--', alpha=0.7)
    
    plt.tight_layout()
    plt.savefig(r"C:\Users\shubh\.gemini\antigravity\brain\9190d3b0-c3bb-4f73-a5e5-fe4adf20020d\metrics.png")
    print("Saved metrics chart to metrics.png")

def plot_gantt(results_adaptive):
    """
    results_adaptive: single result dictionary from the adaptive run
    """
    logs = results_adaptive["logs"]
    
    # Setup process colors
    pids = list(set([log.pid for log in logs]))
    colors = plt.cm.get_cmap('tab10', len(pids))
    pid_color = {pid: colors(i) for i, pid in enumerate(pids)}
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    for log in logs:
        ax.broken_barh([(log.start_time, log.duration)], (10 * log.pid, 8), 
                       facecolors=(pid_color[log.pid]))
        
        # Annotate quantum
        ax.text(log.start_time + log.duration/2, 10 * log.pid + 4, str(log.quantum_used), 
                ha='center', va='center', color='white', fontweight='bold', fontsize=9)
    
    ax.set_ylim(5, 10 * max(pids) + 15)
    ax.set_xlim(0, max([log.end_time for log in logs]) + 5)
    
    ax.set_xlabel('Time')
    ax.set_yticks([10 * pid + 4 for pid in pids])
    ax.set_yticklabels([f'P{pid}' for pid in pids])
    
    ax.set_title('Adaptive Round Robin Gantt Chart (Number indicates Quantum used)')
    ax.grid(True, axis='x', linestyle='--', alpha=0.7)
    
    plt.tight_layout()
    plt.savefig(r"C:\Users\shubh\.gemini\antigravity\brain\9190d3b0-c3bb-4f73-a5e5-fe4adf20020d\gantt.png")
    print("Saved Gantt chart to gantt.png")
