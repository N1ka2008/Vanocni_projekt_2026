import json
import os
from Doctor import Doctor


class Problem:
    def __init__(self, doctors, slots, rules=None):
        self.doctors = doctors
        self.slots = slots
        self.rules = rules or []

    @staticmethod
    def from_file(path):
        if not os.path.exists(path):
            raise ValueError(f"File {path} does not exist")

        with open(path, "r", encoding="utf-8") as file:
            try:
                hospital = json.load(file)
            except json.JSONDecodeError as e:
                raise ValueError(f"Wrong JSON format: {e}")

        if "doctors" not in hospital:
            raise ValueError(f"There are no doctors in {path}")
        if "slots" not in hospital:
            raise ValueError(f"There are no slots in {path}")

        names = []
        doctors = []
        for d in hospital["doctors"]:
            if "name" not in d or "surname" not in d:
                raise ValueError("A doctor does not have a name or a surname")
            doctor = Doctor(d["name"], d["surname"], d.get("qualifications", []))
            if doctor.full_name() in names:
                raise ValueError(f"Doctor {doctor.full_name()} is listed more than once")
            names.append(doctor.full_name())
            doctors.append(doctor)

        slots = []
        for s in hospital["slots"]:
            if len(s) != 3:
                raise ValueError(f"Shift {s} must have 3 values: day, type, need")
            if s[1] != "D" and s[1] != "N":
                raise ValueError(f"Shift {s}: type must be 'D' or 'N'")
            if s[2] <= 0:
                raise ValueError(f"Shift {s}: need must be positive")
            slots.append(tuple(s))

        rules = hospital.get("rules", [])
        for rule in rules:
            if not isinstance(rule, str):
                raise ValueError(f"Rule {rule} must be a string")

        problem = Problem(doctors, slots, rules)

        empty = [set() for _ in slots]
        for rule in rules:
            try:
                eval(rule, problem.make_tools(empty))
            except Exception as e:
                raise ValueError(f"Rule '{rule}' is wrong: {e}")

        return problem

    def doctor_names(self):
        names = []
        for doctor in self.doctors:
            names.append(doctor.full_name())
        return names

    def candidates(self, schedule, slot_index):
        result = []
        for name in self.doctor_names():
            if name not in schedule[slot_index]:
                result.append(name)
        return result

    def is_valid(self, schedule):
        if len(schedule) != len(self.slots):
            return False
        for i in range(len(self.slots)):
            if len(schedule[i]) > self.slots[i][2]:
                return False
        tools = self.make_tools(schedule)
        for rule in self.rules:
            if not eval(rule, tools):
                return False
        return True

    def make_tools(self, schedule):
        slots = self.slots
        doctors = self.doctors

        def shifts(name, kind=None):
            count = 0
            for i in range(len(schedule)):
                if name in schedule[i] and (kind is None or slots[i][1] == kind):
                    count += 1
            return count

        def never(name, days=None, kind=None):
            for i in range(len(schedule)):
                if name in schedule[i]:
                    if (days is None or slots[i][0] in days) and (kind is None or slots[i][1] == kind):
                        return False
            return True

        def only(name, kind):
            return shifts(name) == shifts(name, kind)

        def not_together(a, b):
            for people in schedule:
                if a in people and b in people:
                    return False
            return True

        def max_per_day(n):
            for i in range(len(schedule)):
                for name in schedule[i]:
                    count = 0
                    for j in range(len(schedule)):
                        if name in schedule[j] and slots[j][0] == slots[i][0]:
                            count += 1
                    if count > n:
                        return False
            return True

        def no_day_after_night():
            for i in range(len(schedule)):
                for j in range(len(schedule)):
                    if slots[i][1] == "N" and slots[j][1] == "D" and slots[j][0] == slots[i][0] + 1:
                        if schedule[i] & schedule[j]:
                            return False
            return True

        def max_nights_per_week(n):
            counts = {}
            for i in range(len(schedule)):
                if slots[i][1] == "N":
                    week = slots[i][0] // 7
                    for name in schedule[i]:
                        key = (name, week)
                        counts[key] = counts.get(key, 0) + 1
                        if counts[key] > n:
                            return False
            return True

        def no_back_to_back():
            for i in range(len(schedule) - 1):
                if schedule[i] & schedule[i + 1]:
                    return False
            return True

        def complete():
            for i in range(len(slots)):
                if len(schedule[i]) < slots[i][2]:
                    return False
            return True

        def has(name, qualification):
            for doctor in doctors:
                if doctor.full_name() == name:
                    return doctor.has_qualification(qualification)
            return

        def works(name, day):
            for i in range(len(schedule)):
                if name in schedule[i] and slots[i][0] == day:
                    return True
            return False

        return {"__builtins__": {}, "schedule": schedule, "slots": slots,
                "shifts": shifts, "never": never, "only": only,
                "not_together": not_together, "max_per_day": max_per_day,
                "no_day_after_night": no_day_after_night, "max_nights_per_week": max_nights_per_week,
                "no_back_to_back": no_back_to_back,
                "complete": complete, "has": has,
                "len": len, "all": all, "any": any, "sum": sum,
                "set": set, "range": range, "enumerate": enumerate,
                "works": works, "min": min, "max": max, "names": [d.full_name() for d in doctors],}