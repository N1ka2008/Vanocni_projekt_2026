from multiprocessing import Process
import time

class Solution(Process):
    def __init__(self, solver_id, problem, settings, task_queue, result_queue, pause_event, stop_event, find_counter, progress):
        super().__init__()
        self.solver_id = solver_id
        self.problem = problem
        self.settings = settings
        self.task_queue = task_queue  # prefixy rozpisu
        self.result_queue = result_queue  # nalezene rozpisy -> hlavni proces
        self.pause_event = pause_event  # set = bez, clear = pauza
        self.stop_event = stop_event  # set = skonci
        self.find_counter = find_counter  # sdilene Value("i")
        self.progress = progress

    def run(self):  # vola se v novem procesu po start()
        self.log("started")
        while True:
            task = self.task_queue.get()
            if task is None:
                break
            self.solve_task(task)
            if self.should_stop():
                break
        self.log("finished")

    def solve_task(self, task):
        schedule = [set(task)] + [set() for _ in self.problem.slots[1:]]
        self.log(f"task {task} started")
        self.search(schedule, 1)
        if self.should_stop():
            self.log(f"task {task} interrupted")
        else:
            self.progress[self.solver_id] += 1
            self.log(f"task {task} done")

    def search(self, schedule, slot_index):
        if self.should_stop():
            return
        if slot_index == len(self.problem.slots):
            self.report(schedule)
            return
        self.fill_slot(schedule, slot_index)

    def fill_slot(self, schedule, slot_index):
        need = self.problem.slots[slot_index][2]
        candidates = self.problem.candidates(schedule, slot_index)
        self.pick(schedule, slot_index, candidates, 0, need)

    def pick(self, schedule, slot_index, candidates, start, need):
        if len(schedule[slot_index]) == need:
            if self.problem.is_valid(schedule):
                self.search(schedule, slot_index + 1)
            return
        for i in range(start, len(candidates)):
            schedule[slot_index].add(candidates[i])
            self.pick(schedule, slot_index, candidates, i + 1, need)
            schedule[slot_index].remove(candidates[i])

    def should_stop(self):
        self.pause_event.wait()
        if self.stop_event.is_set():
            return True
        if self.settings.mode == "LIMIT" and self.find_counter.value >= self.settings.limit_n:
            return True
        return False

    def report(self, schedule):
        with self.find_counter.get_lock():
            if self.settings.mode == "LIMIT" and self.find_counter.value >= self.settings.limit_n:
                return
            self.find_counter.value += 1
            number = self.find_counter.value
            self.result_queue.put([set(s) for s in schedule])
            self.log(f"found {number} solutions")

    def log(self, text):
        with open("log.txt", "a", encoding="utf-8") as f:
            f.write(f"{time.time()} solver {self.solver_id}: {text}\n")