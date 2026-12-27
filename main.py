import os
from Problem import Problem
from Settings import Settings
from Controller import Controller

PATH = "nemocnice.json"
EXPORT_PATH = "rozpisy.txt"
DAYS = ["Po", "Út", "St", "Čt", "Pá", "So", "Ne"]
settings = Settings()


def load(path):
    try:
        problem = Problem.from_file(path)
    except ValueError as e:
        print("Error:", e)
        return None
    print("Loaded doctors:", problem.doctor_names())
    return Controller(problem, settings)


def show_solutions(controller):
    controller.collect_results()
    for number, schedule in enumerate(controller.solutions, 1):
        print(f"Solution {number}")
        for slot, doctors in zip(controller.problem.slots, schedule):
            print(f"  day {slot[0]} {slot[1]}: {', '.join(sorted(doctors))}")


def export(controller):
    controller.collect_results()
    if len(controller.solutions) == 0:
        print("Nothing to export")
        return
    problem = controller.problem
    with open(EXPORT_PATH, "w", encoding="utf-8") as f:
        f.write(f"Found schedules: {len(controller.solutions)}\n")
        for number, schedule in enumerate(controller.solutions, 1):
            f.write(f"\nSchedule {number}\n")
            for slot, doctors in zip(problem.slots, schedule):
                f.write(f"  {DAYS[slot[0] % 7]} {slot[0] + 1} {slot[1]}: {', '.join(sorted(doctors))}\n")
    print(f"Saved to {EXPORT_PATH}")


def change_mode():
    mode = input("UNLIMITED / LIMIT / TIMEOUT: ").upper()
    settings.set_mode(mode)
    if mode == "LIMIT":
        settings.set_limit(int(input("limit: ")))
    if mode == "TIMEOUT":
        settings.set_timeout(int(input("timeout (s): ")))
    print(settings.describe())


def change_solvers():
    settings.set_solvers(int(input("solvers: ")))
    print(settings.describe())


def menu(controller):
    while True:
        print("\n" + settings.describe())
        print("1 start  2 pause  3 resume  4 status  5 restart")
        print("6 results  7 reload file  8 mode  9 solvers  10 export  0 exit")
        choice = input("> ")
        try:
            match choice:
                case "1":
                    controller.start()
                case "2":
                    controller.pause()
                case "3":
                    controller.resume()
                case "4":
                    print(controller.status())
                case "5":
                    controller.restart()
                case "6":
                    show_solutions(controller)
                case "7":
                    new_controller = load(PATH)
                    if new_controller is not None:
                        controller.stop()
                        controller = new_controller
                case "8":
                    change_mode()
                case "9":
                    change_solvers()
                case "10":
                    export(controller)
                case "0":
                    controller.stop()
                    break
                case _:
                    print("Unknown option")
        except ValueError as e:
            print("Error:", e)


if __name__ == "__main__":
    if os.path.exists(EXPORT_PATH):
        os.remove(EXPORT_PATH)
    controller = load(PATH)
    if controller is not None:
        menu(controller)