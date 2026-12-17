import json
import os
from Doctor import doctor

class Problem:
    def __init__(self, doctors, slots, rules=None):
        self.doctors = doctors  # list[Doctor]
        self.slots = slots  # list[(den, druh, potreba)], např. (0, "D", 2)
        self.rules = rules or []  # zatím prázdné, řeší se na konec


    def from_file(path):
        if not os.path.exists(path):
            raise ValueError(f"File {path} does not exist")

        with open(path, "r", encoding="utf-8") as file:
            try:
                hospital = json.load(file)
            except json.JSONDecodeError as e:
                raise ValueError(f"Wrong JSON format")

        if "doctors" not in hospital:
            raise ValueError(f"there are no doctors in {path}")
        if "slots" not in hospital:
            raise ValueError(f"there are no slots in {path}")

        names = []
        doctors = []
        for d in hospital["doctors"]:
            if "name" not in d or "surname" not in d:
                raise ValueError("A doctor does not have a name or a surname")
            full_name = d["name"] + " " + d["surname"]
            if full_name in names:
                raise ValueError(f"Doctor {full_name} is loaded more than once")
            names.append(full_name)
            doctors.append(doctor(d["name"], d["surname"], d.get("qualifications", [])))


        slots = []
        for s in hospital["slots"]:
            if len(s) != 3:
                raise ValueError(f"Shift {s} must have 3 values : day, type, need")
            if s[1] != "day" and s[1] != "night":
                raise ValueError(f"Shift {s}: type must be 'day' or 'night'")
            if s[2] <= 0:
                raise ValueError(f"Shift {s}: need cannot be less than 0")
            slots.append(tuple(s))

        rules = []
        for r in hospital.get("rules", []):
            rules.append(tuple(r))

        return Problem(doctors, slots, rules)


    def doctor_names(self):
        names = []
        for name in self.doctors:
            names.append(doctor.name + " " + doctor.surname)
        return names

    def candidates(self, schedule, slot_index):
        result = []
        for name in self.doctor_names():
            if name not in schedule[slot_index]:
                result.append(name)
        return result








