class Doctor:
    def __init__(self, name, surname, qualifications=()):
        self.name = name
        self.surname = surname
        self.qualifications = set(qualifications)

    def full_name(self):
        return self.name + " " + self.surname

    def has_qualification(self, qualification):
        return qualification in self.qualifications