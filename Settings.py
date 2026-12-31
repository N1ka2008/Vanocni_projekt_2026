class Settings:
    """Settings: mode, limits and number of solver processes."""

    def __init__(self, mode="LIMIT", limit_n=1, timeout_sec=60, n_solvers=4):
        """
        :param mode: "UNLIMITED", "LIMIT" or "TIMEOUT"
        :param limit_n: number of solutions to find in LIMIT mode
        :param timeout_sec: time limit in seconds for TIMEOUT mode
        :param n_solvers: number of parallel solver processes
        """
        self.mode = mode
        self.limit_n = limit_n
        self.timeout_sec = timeout_sec
        self.n_solvers = n_solvers

    def set_mode(self, mode):
        """
        Change the mode

        :param mode: "UNLIMITED", "LIMIT" or "TIMEOUT"
        :return: None
        :raises ValueError: if the mode is not one of the three allowed values
        """
        if mode != "LIMIT" and mode != "UNLIMITED" and mode != "TIMEOUT":
            raise ValueError(f"Mode {mode} is not valid")
        else:
            self.mode = mode

    def set_limit(self, limit_n):
        """
        Change the number of solutions searched in LIMIT mode.

        :param limit_n: number of solutions, 1 to 100
        :return: None
        :raises ValueError: if the number is out of range
        """
        if limit_n <= 0 or limit_n > 100:
            raise ValueError(f"Limit {limit_n} has to be between 1 and 100")
        else:
            self.limit_n = limit_n

    def set_timeout(self, timeout_sec):
        """
        Change the time limit used in TIMEOUT mode.

        :param timeout_sec: seconds, 1 to 600
        :return: None
        :raises ValueError: if the number is out of range
        """
        if timeout_sec <= 0 or timeout_sec > 600:
            raise ValueError(f"Timeout seconds {timeout_sec} have to be between 1 and 600")
        else:
            self.timeout_sec = timeout_sec

    def set_solvers(self, n_solvers):
        """
        Change the number of solver processes.

        :param n_solvers: number of processes, 1 to 30
        :return: None
        :raises ValueError: if the number is out of range
        """
        if n_solvers <= 0 or n_solvers > 30:
            raise ValueError(f"The number of solvers {n_solvers} has to be between 1 and 30")
        else:
            self.n_solvers = n_solvers


    def describe(self):
        """
        Summarize the current settings for the menu and the log.

        :return: one line of text with the mode and its relevant values
        """
        text = f"mode: {self.mode}, solvers: {self.n_solvers}"
        if self.mode == "LIMIT":
            text += f", limit of solutions: {self.limit_n}"
        if self.mode == "TIMEOUT":
            text += f", timeout seconds: {self.timeout_sec}"
        return text