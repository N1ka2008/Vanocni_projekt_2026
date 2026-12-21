from multiprocessing import Process
from time import time

class Solution(Process):
    def __init__(self, solver_id, problem, settings, task_queue, result_queue, pause, stop, counter):
        super().__init__()
        self.solver_id = solver_id
        self.problem = problem
        self.settings = settings
        self.task_queue = task_queue  # prefixy rozpisu
        self.result_queue = result_queue  # nalezene rozpisy -> hlavni proces
        self.pause = pause  # set = bez, clear = pauza
        self.stop = stop  # set = skonci
        self.counter = counter  # sdilene Value("i")

    def run(self):  # vola se v novem procesu po start()
        pass

    def log(self, text):
        with open("log.txt", "a", encoding="utf-8") as f:
            f.write(f"{time.time()} solver {self.solver_id}: {text}\n")