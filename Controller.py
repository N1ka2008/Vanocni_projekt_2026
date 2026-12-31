import time
import queue
import threading
from multiprocessing import Queue, Event, Value, Array
from Solution import Solution


class Controller:
    """COntroller for the main process: starts, pauses, stops and watches the solver processes."""

    def __init__(self, problem, settings):
        """
        :param problem: the hospital data and rules
        :param settings: mode and limits of the run
        """
        self.problem = problem
        self.settings = settings
        self.solvers = []
        self.solutions = []
        self.start_time = None
        self.end_time = None
        self.run_id = 0
        self.total_tasks = 0
        self.task_queue = None
        self.result_queue = None
        self.pause_event = None
        self.stop_event = None
        self.found_counter = None
        self.progress = None

    def log(self, text):
        """
        Append one line with time to log.txt.

        :param text: message to write
        :return: None
        """
        with open("log.txt", "a", encoding="utf-8") as f:
            f.write(f"{time.time()} controller: {text}\n")

    def choose(self, names, k, start, current, result):
        """
        Recursively collect all groups of k names

        :param names: names to choose from
        :param k: size of each group
        :param start: first index that may still be used
        :param current: group being built
        :param result: output list, receives copies of finished groups
        :return: None
        """
        if len(current) == k:
            result.append(list(current))
            return
        for i in range(start, len(names)):
            current.append(names[i])
            self.choose(names, k, i + 1, current, result)
            current.pop()

    def make_tasks(self):
        """
        Create the tasks: all valid occupations of the first slot.

        :return: list of groups of names for slot 0
        """
        choices = []
        self.choose(self.problem.doctor_names(), self.problem.slots[0][2], 0, [], choices)
        tasks = []
        for choice in choices:
            schedule = [set(choice)] + [set() for _ in self.problem.slots[1:]]
            if self.problem.is_valid(schedule):
                tasks.append(choice)
        return tasks
    def start(self):
        """
        Create shared objects, start the solver processes and the thread.

        :return: None
        :raises ValueError: if a computation is already running or there are no slots
        """
        if len(self.solvers) > 0:
            raise ValueError("Computation is already running")
        if len(self.problem.slots) == 0:
            raise ValueError("There are no slots to plan")

        self.run_id += 1
        self.task_queue = Queue()
        self.result_queue = Queue()
        self.pause_event = Event()
        self.stop_event = Event()
        self.found_counter = Value("i", 0)
        self.progress = Array("i", self.settings.n_solvers)
        self.pause_event.set()
        self.solutions = []
        self.end_time = None

        tasks = self.make_tasks()
        self.total_tasks = len(tasks)

        for i in range(self.settings.n_solvers):
            solver = Solution(i, self.problem, self.settings, self.task_queue,
                              self.result_queue, self.pause_event,
                              self.stop_event, self.found_counter, self.progress)
            solver.start()
            self.solvers.append(solver)

        for task in tasks:
            self.task_queue.put(task)
        for _ in range(self.settings.n_solvers):
            self.task_queue.put(None)

        self.start_time = time.time()
        self.log(f"started: {self.settings.describe()}")
        threading.Thread(target=self.watch, args=(self.run_id,), daemon=True).start()

    def watch(self, run_id):
        """
        Thread body: checks every 0.5s whether the run is finished, then stops it and prints the summary.

        :param run_id: number of the run this thread watches, the thread ends when it changes
        :return: None
        """
        while self.run_id == run_id:
            time.sleep(0.5)
            if self.run_id == run_id and self.is_finished():
                self.stop()
                print("\n" + self.summary())
                return

    def pause(self):
        """
        Pause all solvers

        :return: None
        :raises ValueError: if nothing is running
        """
        if len(self.solvers) == 0:
            raise ValueError("Nothing is running")
        self.pause_event.clear()
        self.log("paused")

    def resume(self):
        """
        Resume paused solvers

        :return: None
        :raises ValueError: if nothing is running
        """
        if len(self.solvers) == 0:
            raise ValueError("Nothing is running")
        self.pause_event.set()
        self.log("resumed")

    def stop(self):
        """
        Terminate all solver processes and collect the remaining results

        :return: None
        """
        if len(self.solvers) == 0:
            return
        self.run_id += 1
        self.stop_event.set()
        self.pause_event.set()
        for solver in self.solvers:
            solver.terminate()
            solver.join()
        self.collect_results()
        self.solvers = []
        self.end_time = time.time()
        self.log("stopped")

    def restart(self):
        """
        Stop the current computation and start it again from the beginning

        :return: None
        """
        self.stop()
        self.start()

    def collect_results(self):
        """
        Move found schedules from the result queue to self.solutions.

        :return: None
        """
        if self.result_queue is None:
            return
        while True:
            try:
                self.solutions.append(self.result_queue.get(timeout=0.2))
            except queue.Empty:
                break

    def is_finished(self):
        """
        Checks whether the process should stop

        :return: True if nothing runs, the TIMEOUT passed or all solvers ended, otherwise False
        """
        if len(self.solvers) == 0:
            return True
        if self.settings.mode == "TIMEOUT" and time.time() - self.start_time > self.settings.timeout_sec:
            return True
        for solver in self.solvers:
            if solver.is_alive():
                return False
        return True

    def summary(self):
        """
        Describe the result of the finished run, including whether the search was complete.

        :return: text such as "No valid schedule exists" or "Found all N valid schedule(s)"
        """
        seconds = round(self.end_time - self.start_time, 1)
        found = len(self.solutions)
        complete = sum(self.progress) == self.total_tasks
        if found == 0 and complete:
            return f"No valid schedule exists ({seconds} s)"
        if complete:
            return f"Found all {found} valid schedule(s) ({seconds} s)"
        return f"Found {found} schedule(s) in {seconds} s, search was not complete (limit / timeout / stopped)"

    def status(self):
        """
        Describe the current state and the activity of each solver.

        :return: status text
        """
        if len(self.solvers) == 0:
            if self.end_time is not None:
                return self.summary()
            return "Not running"
        self.collect_results()
        state = "running" if self.pause_event.is_set() else "paused"
        elapsed = round(time.time() - self.start_time)
        lines = [f"{state}, found: {self.found_counter.value}, time: {elapsed} s, "
                 f"tasks done: {sum(self.progress)}/{self.total_tasks}"]
        for solver in self.solvers:
            mark = "working" if solver.is_alive() else "finished"
            lines.append(f"  solver {solver.solver_id}: {mark}, tasks done: {self.progress[solver.solver_id]}")
        return "\n".join(lines)