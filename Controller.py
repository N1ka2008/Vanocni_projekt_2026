import time
import queue
from multiprocessing import Queue, Event, Value
from Solution import Solution

class Controller:
    def __init__(self, problem, settings):
        self.problem = problem
        self.settings = settings
        self.solvers = []
        self.solutions = []
        self.start_time = None
        # sdílené objekty, vytvoří se až v start()
        self.task_queue = None
        self.result_queue = None
        self.pause = None  # set = bez, clear = pauza
        self.stop = None # set = skonci
        self.counter = None

    def log(self, text):
        with open("log.txt", "a", encoding="utf-8") as f:
            f.write(f"{time.time()} controller: {text}\n")
     
    def choose(self, names, k, start, current, result):
        """Rekurzivne vybere z jmen bez opakovani."""
        if len(current) == k:
            result.append(list(current))
            return
        for i in range(start, len(names)):
            current.append(names[i])
            self.choose(names, k, i + 1, current, result)
            current.pop()

    def make_tasks(self):
        """Vrati vsechny platne obsazeni prvniho slotu => zacatky rozpisu"""
        choices = []
        self.choose(self.Problem.doctors(), self.Problem.slots[0][2], 0, [], choices)
        tasks = []
        for choice in choices:
            schedule = [set(choice)] + [set() for _ in self.Problem.slots[1:]]
            if self.Problem.is_valid(schedule):
                tasks.append(choice)
        return tasks

    def start(self):
        if len(self.solvers) > 0:
            raise ValueError("Computation is already running")
        if len(self.Problem.slots) == 0:
            raise ValueError("There are no slots to plan")

        self.task_queue = Queue()
        self.result_queue = Queue()
        self.pause = Event()
        self.stop = Event()
        self.counter = Value("i", 0)
        self.pause.set()
        self.solutions = []

        for task in self.make_tasks():
            self.task_queue.put(task)
        for _ in range(self.settings.n_solvers):
            self.task_queue.put(None)        # None = solver skonci

        for i in range(self.settings.n_solvers):
            solver = Solution(i, self.problem, self.settings, self.task_queue,
                            self.result_queue, self.pause,
                            self.stop, self.counter)
            solver.start()
            self.solvers.append(solver)

        self.start_time = time.time()
        self.log(f"started: {self.settings.describe()}")


    def pause_ev(self):
        if len(self.solvers) == 0:
            raise ValueError("Nothing is running")
        self.pause.clear()
        self.log("paused")

    def stop_ev(self):
        if len(self.solvers) == 0:
            return
        self.pause.set()  # probudi pausnute solvery
        self.stop.set()
        for solver in self.solvers:
            solver.terminate()  # ukonci proces
            solver.join()
        self.collect_results()
        self.solvers = []
        self.log("stopped")

    def resume(self):
        if len(self.solvers) == 0:
            raise ValueError("Nothing is running")
        self.pause.set()
        self.log("resumed")

    def restart(self):
        self.stop_ev()
        self.start()

    def is_finished(self):
        if len(self.solvers) == 0:
            return True
        if self.Settings.mode == "LIMIT" and self.counter.value >= self.Settings.limit_n:
            return True
        if self.Settings.mode == "TIMEOUT" and time.time() - self.start_time > self.Settings.timeout_sec:
            return True
        for solver in self.solvers:
            if solver.is_alive():
                return False
        return True

    def status(self):
        if len(self.solvers) == 0:
            return "Not running"
        self.collect_results()
        alive = 0
        for solver in self.solvers:
            if solver.is_alive():
                alive += 1
        state = "running" if self.pause.is_set() else "paused"
        passed_time = round(time.time() - self.start_time)
        return (f"{state}, solvers alive: {alive}/{len(self.solvers)}, "
                f"found: {self.counter.value}, time: {passed_time} s")

    def collect_results(self):
        """Presune nalezene rozpisy do self.solutions."""
        while True:
            try:
                self.solutions.append(self.result_queue.get_nowait())
            except queue.Empty:
                break