def fcfs(tasks):
    tasks = sorted(tasks, key=lambda x: x.arrival)
    time = 0
    gantt = []

    for task in tasks:
        if time < task.arrival:
            time = task.arrival

        task.start_time = time
        gantt.append((task.task_id, time, time + task.burst))

        time += task.burst
        task.finish_time = time

        task.turnaround_time = task.finish_time - task.arrival
        task.waiting_time = task.turnaround_time - task.burst
        task.status = "Completed"

    return tasks, gantt
