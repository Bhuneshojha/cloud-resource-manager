def round_robin(tasks, quantum=2):
    queue = []
    gantt = []
    time = 0

    tasks = sorted(tasks, key=lambda x: x.arrival)
    remaining = tasks.copy()

    while remaining or queue:
        while remaining and remaining[0].arrival <= time:
            queue.append(remaining.pop(0))

        if not queue:
            time += 1
            continue

        task = queue.pop(0)

        if task.start_time is None:
            task.start_time = time

        exec_time = min(quantum, task.remaining)

        gantt.append((task.task_id, time, time + exec_time))

        task.remaining -= exec_time
        time += exec_time

        while remaining and remaining[0].arrival <= time:
            queue.append(remaining.pop(0))

        if task.remaining > 0:
            queue.append(task)
        else:
            task.finish_time = time
            task.status = "Completed"

    return tasks, gantt
