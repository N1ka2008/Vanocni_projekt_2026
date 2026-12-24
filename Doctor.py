class doctor:
    def __init__(self, name, surname, qualifications=()):
        self.name = name
        self.surname = surname
        self.qualifications = set(qualifications)

    def full_name(self):
        return self.name + " " + self.surname