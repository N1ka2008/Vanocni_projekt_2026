class Problem:
    def __init__(self, doctors, slots, rules=None):
        self.doctors = doctors  # list[Doctor]
        self.slots = slots  # list[(den, druh, potreba)], např. (0, "D", 2)
        self.rules = rules or []  # zatím prázdné, řeší se na konec