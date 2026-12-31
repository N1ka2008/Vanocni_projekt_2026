class Doctor:
    """One doctor: name, surname and a set of qualifications."""

    def __init__(self, name, surname, qualifications=()):
        """
        :param name: first name of the doctor
        :param surname: surname of the doctor
        :param qualifications: iterable of qualification names
        """
        self.name = name
        self.surname = surname
        self.qualifications = set(qualifications)

    def full_name(self):
        """
        Build the identifier used for the doctor in rules and schedules.

        :return: "name surname" as one string
        """
        return self.name + " " + self.surname

    def has_qualification(self, qualification):
        """
        :param qualification: name of the qualification to look for
        :return: True if the doctor has this qualification, otherwise False
        """
        return qualification in self.qualifications