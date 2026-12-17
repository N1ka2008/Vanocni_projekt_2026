class Settings:
    def __init__(self, mode="LIMIT", limit_n=1, timeout_sec=60, n_solvers=4):
        self.mode = mode  # "UNLIMITED" / "LIMIT" / "TIMEOUT"
        self.limit_n = limit_n
        self.timeout_sec = timeout_sec
        self.n_solvers = n_solvers

    def set_mode(self, mode):
        if mode != "LIMIT" and mode != "UNLIMITED" and mode != "TIMEOUT":
            raise ValueError(f"Mode {mode} is not valid")
        else:
            self.mode = mode

    def set_limit(self, limit_n):
        if limit_n <= 0 or limit_n > 100:
            raise ValueError(f"Limit {limit_n} has to be between 1 and 100")
        else:
            self.limit_n = limit_n

    def set_timeout(self, timeout_sec):
        if timeout_sec <= 0 or timeout_sec > 600:
            raise ValueError(f"Timeout seconds {timeout_sec} have to be between 1 and 600")
        else:
            self.timeout_sec = timeout_sec

    def set_solvers(self, n_solvers):
        if n_solvers <= 0 or n_solvers > 30:
            raise ValueError(f"The number of solvers {n_solvers} has to be between 1 and 30")
        else:
            self.n_solvers = n_solvers


    def describe(self):
        text = f"mode: {self.mode}, solvers: {self.n_solvers}"
        if self.mode == "LIMIT":
            text += f", limit of solutions: {self.limit_n}"
        if self.mode == "TIMEOUT":
            text += f", timeout seconds: {self.timeout_sec}"
        return text
