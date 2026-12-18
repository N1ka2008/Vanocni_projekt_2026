class Controller:
    def __init__(self, problem, settings):
        self.problem = problem
        self.settings = settings
        self.solvers = []
        self.solutions = []
        self.start_time = None

        self.task_queue = None
        self.result_queue = None
        self.pause = None
        self.stop = None
        self.counter = None

    def start(self):
        pass

    def stop(self):
        pass

    def stop(self):
        pass

    def resume(self):
        pass

    def restart(self):
        pass

    def status(self):
        pass