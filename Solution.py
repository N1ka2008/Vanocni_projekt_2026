from multiprocessing import Process
import time

class Solution(Process):
    """A solver process: takes tasks from a queue and searches schedules by backtracking"""

    def __init__(self, solver_id, problem, settings, task_queue, result_queue, pause_event, stop_event, find_counter, progress):
        """
        :param solver_id: number of this solver, index into progress
        :param problem: the hospital data and rules
        :param settings: mode and limits of the run
        :param task_queue: queue of tasks, None means no more work
        :param result_queue: queue where found schedules are sent
        :param pause_event: set = run, clear = pause
        :param stop_event: set = finish
        :param find_counter: shared number of found solutions
        :param progress: shared array, finished tasks per solver
        """
        super().__init__()
        self.solver_id = solver_id
        self.problem = problem
        self.settings = settings
        self.task_queue = task_queue
        self.result_queue = result_queue
        self.pause_event = pause_event
        self.stop_event = stop_event
        self.find_counter = find_counter
        self.progress = progress

    def run(self):
        """
        Main loop of the process, called automatically after start().
        Takes tasks until it gets None or has to stop.

        :return: None
        """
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
        """
        Search all schedules that start with the given occupation of slot 0.

        :param task: list of doctor names for the first slot
        :return: None
        """
        schedule = [set(task)] + [set() for _ in self.problem.slots[1:]]
        self.log(f"task {task} started")
        self.search(schedule, 1)
        if self.should_stop():
            self.log(f"task {task} interrupted")
        else:
            self.progress[self.solver_id] += 1
            self.log(f"task {task} done")

    def search(self, schedule, slot_index):
        """
        Recursive backtracking over the slots.

        :param schedule: partial schedule, list of sets of names
        :param slot_index: index of the slot to fill now
        :return: None
        """
        if self.should_stop():
            return
        if slot_index == len(self.problem.slots):
            self.report(schedule)
            return
        self.fill_slot(schedule, slot_index)

    def fill_slot(self, schedule, slot_index):
        """
        Prepare the candidates for one slot and try all their combinations.

        :param schedule: partial schedule
        :param slot_index: index of the slot to fill
        :return: None
        """
        need = self.problem.slots[slot_index][2]
        candidates = self.problem.candidates(schedule, slot_index)
        self.pick(schedule, slot_index, candidates, 0, need)

    def pick(self, schedule, slot_index, candidates, start, need):
        """
        Choose `need` doctors from the candidates
        A full valid slot continues with the next slot, then the choice is undone

        :param schedule: partial schedule, modified in place and restored
        :param slot_index: index of the slot being filled
        :param candidates: names that can be tried on this slot
        :param start: first candidate index that may still be used
        :param need: number of doctors the slot requires
        :return: None
        """
        if len(schedule[slot_index]) == need:
            if self.problem.is_valid(schedule):
                self.search(schedule, slot_index + 1)
            return
        for i in range(start, len(candidates)):
            schedule[slot_index].add(candidates[i])
            self.pick(schedule, slot_index, candidates, i + 1, need)
            schedule[slot_index].remove(candidates[i])

    def should_stop(self):
        """
        Wait while paused, then check whether the search has to end.

        :return: True if stop was requested or the LIMIT is reached, otherwise False
        """
        self.pause_event.wait()
        if self.stop_event.is_set():
            return True
        if self.settings.mode == "LIMIT" and self.find_counter.value >= self.settings.limit_n:
            return True
        return False

    def report(self, schedule):
        """
        Store a complete schedule. The counter is checked and changed under a lock,
        so multiple solvers cannot exceed the limit.

        :param schedule: complete valid schedule
        :return: None
        """
        with self.find_counter.get_lock():
            if self.settings.mode == "LIMIT" and self.find_counter.value >= self.settings.limit_n:
                return
            self.find_counter.value += 1
            number = self.find_counter.value
            self.result_queue.put([set(s) for s in schedule])
            self.log(f"found {number} solutions")

    def log(self, text):
        """
        Append one line with time and solver id to log.txt.

        :param text: message to write
        :return: None
        """
        with open("log.txt", "a", encoding="utf-8") as f:
            f.write(f"{time.time()} solver {self.solver_id}: {text}\n")