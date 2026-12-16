class Settings:
    def __init__(self, mode="LIMIT", limit_n=1, timeout_sec=60, n_solvers=4):
        self.mode = mode  # "UNLIMITED" / "LIMIT" / "TIMEOUT"
        self.limit_n = limit_n
        self.timeout_sec = timeout_sec
        self.n_solvers = n_solvers