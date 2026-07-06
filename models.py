class CloudTask:
    def __init__(self, task_id, arrival, burst, priority, cpu_req, ram_req):
        self.task_id = task_id
        self.arrival = arrival
        self.burst = burst
        self.priority = priority
        self.cpu_req = cpu_req
        self.ram_req = ram_req

        self.remaining = burst
        self.start_time = None
        self.finish_time = None

        # NEW
        self.waiting_time = 0
        self.turnaround_time = 0

        self.status = "Waiting"


class VM:
    def __init__(self, vm_id, cpu, ram):
        self.vm_id = vm_id
        self.total_cpu = cpu
        self.total_ram = ram
        self.used_cpu = 0
        self.used_ram = 0
        self.tasks = []

    def can_allocate(self, task):
        return (
            self.used_cpu + task.cpu_req <= self.total_cpu
            and self.used_ram + task.ram_req <= self.total_ram
        )

    def allocate(self, task):
        self.used_cpu += task.cpu_req
        self.used_ram += task.ram_req
        self.tasks.append(task)

    def release(self, task):
        self.used_cpu -= task.cpu_req
        self.used_ram -= task.ram_req
        if task in self.tasks:
            self.tasks.remove(task)
