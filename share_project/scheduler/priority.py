def priority_schedule(tasks):
    completed = []
    gantt = []
    time = 0
    remaining = tasks.copy()

    while remaining:
        available = [t for t in remaining if t.arrival <= time]

        if not available:
            time += 1
            continue

        task = min(available, key=lambda x: x.priority)
        remaining.remove(task)

        task.start_time = time
        gantt.append((task.task_id, time, time + task.burst))

        time += task.burst
        task.finish_time = time

        task.turnaround_time = task.finish_time - task.arrival
        task.waiting_time = task.turnaround_time - task.burst
        task.status = "Completed"

        completed.append(task)

    return completed, gantt
