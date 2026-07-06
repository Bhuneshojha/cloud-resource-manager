from models import VM


class CloudManager:
    def __init__(self):
        self.vms = [
            VM("VM1", 4, 8),
            VM("VM2", 8, 16),
            VM("VM3", 16, 32)
        ]
        self.logs = []

    def assign_task(self, task):
        possible = [vm for vm in self.vms if vm.can_allocate(task)]

        if not possible:
            self.logs.append(f"Task {task.task_id}: No VM available")
            return False

        best_vm = min(
            possible,
            key=lambda vm: vm.used_cpu / vm.total_cpu
        )

        best_vm.allocate(task)
        task.status = f"Running on {best_vm.vm_id}"

        self.logs.append(
            f"Task {task.task_id} assigned to {best_vm.vm_id}"
        )

        return True
