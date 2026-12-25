from Problem import Problem
from Settings import Settings
from Controller import Controller

PATH = "nemocnice.json"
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


def change_settings():
    print(settings.describe())
    print("a mode  b limit  c timeout  d solvers")
    choice = input("> ")
    if choice == "a":
        settings.set_mode(input("UNLIMITED / LIMIT / TIMEOUT: "))
    elif choice == "b":
        settings.set_limit(int(input("limit: ")))
    elif choice == "c":
        settings.set_timeout(int(input("timeout (s): ")))
    elif choice == "d":
        settings.set_solvers(int(input("solvers: ")))
    print(settings.describe())


def menu(controller):
    while True:
        if controller.is_finished():
            controller.stop_ev()
        print("\n1 start  2 pause  3 resume  4 status  5 restart")
        print("6 results  7 reload file  8 settings  0 exit")
        choice = input("> ")
        try:
            if choice == "1":
                controller.start()
            elif choice == "2":
                controller.pause()
            elif choice == "3":
                controller.resume()
            elif choice == "4":
                print(controller.status())
            elif choice == "5":
                controller.restart()
            elif choice == "6":
                show_solutions(controller)
            elif choice == "7":
                new_controller = load(PATH)
                if new_controller is not None:
                    controller.stop_ev()
                    controller = new_controller
            elif choice == "8":
                change_settings()
            elif choice == "0":
                controller.stop_ev()
                break
            else:
                print("Unknown option")
        except ValueError as e:
            print("Error:", e)


if __name__ == "__main__":
    settings.set_mode("LIMIT")
    settings.set_limit(5)
    controller = load(PATH)
    if controller is not None:
        menu(controller)