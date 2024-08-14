import json
import pickle
import datetime
from config import *
from enum import Enum
from uuid import uuid4, UUID

class Classes(Enum):
    C0_6 = (0, 1, 2, 3, 4, 5, 6)
    C7_9 = (7, 8, 9)
    C10_12 = (10, 11, 12)
    C13_15 = (13, 14, 15, 16, 17, 18)

    @staticmethod
    def from_age(age):
        for classe in Classes._member_map_:
            c: Classes = Classes._member_map_[classe] # type: ignore
            if age in c.value:
                return c
        return Classes.C13_15
     
    @staticmethod
    def get_responsable(classe: 'Classes'):
        match classe:
            case Classes.C0_6:
                return CLASSE_RESPONSABLE["0_6"]
            case Classes.C7_9:
                return CLASSE_RESPONSABLE["7_9"]
            case Classes.C10_12:
                return CLASSE_RESPONSABLE["10_12"]
            case Classes.C13_15:
                return CLASSE_RESPONSABLE["13_15"]
            case _:
                return CLASSE_RESPONSABLE["default"]
    
    @staticmethod
    def get_name(classe: 'Classes'):
        match classe:
            case Classes.C0_6:
                return "0-6"
            case Classes.C7_9:
                return "7-9"
            case Classes.C10_12:
                return "10-12"
            case Classes.C13_15:
                return "13-15"

class PointSystem:
    def __init__(self):
        self.points_by_day = {}
        self.total_points = 0
        self.len_points = 0

    def add_points(self, data: dict):
        day = datetime.datetime.now().strftime("%d")

        if day not in self.points_by_day:
            self.points_by_day[day] = {"points": 0, "points_details": {}}
            
        for point_name, is_active in data.items():
            if point_name.upper() not in Point.__members__:
                raise ValueError(f"Invalid point name: {point_name}")
            if is_active and point_name.upper() in self.points_by_day[day]["points_details"]:
                print(f"Point {point_name} has already been registered for today.")
                continue
            if is_active:
                self.total_points += Point[point_name.upper()].value
                self.len_points += 1
                self.points_by_day[day]["points"] += Point[point_name.upper()].value
                self.points_by_day[day]["points_details"][point_name.upper()] = Point[point_name.upper()].value

    def get_points_by_day(self):
        return self.points_by_day

    def get_total_points(self):
        return self.total_points

    def get_presence_today(self):
        """
        Return if the student was here today
        """
        day = datetime.datetime.now().strftime("%d")
        if day not in self.points_by_day:
            return False
        return Point.PRESENCE.name in self.points_by_day[day]["points_details"]

class Studant(PointSystem):
    """
    Represents a student with their ID and name.
    """
    id: UUID
    name: str
    age: int
    responsable_name: str
    responsable_number: str
    address: str
    classe: Classes
    sex: str
    
    def __init__(self, name: str, age: str, address: str, responsable_name: str, responsable_number: str, sex: str) -> None:
        self.id = uuid4()
        self.name = name
        self.age = int(age)
        self.address = address
        self.responsable_name = responsable_name
        self.responsable_number = responsable_number
        self.classe = Classes.from_age(self.age)
        self.sex = sex
        super().__init__()

    @staticmethod
    def from_json(data):
        data = {
            "name": "",
            "age": "0",
            "address": "",
            "responsable": "",
            "responsable_number": "",
            "sex": "male"
        } | data

        name = data["name"]
        age = data["age"]
        
        if data["address"] == "":
            address = DEFAULT_ADDRESS
        else:
            address = data["address"]

        classe = Classes.from_age(int(age))
        
        if data["responsable"] == "":
            responsable_name = Classes.get_responsable(classe)
        else:
            responsable_name = data["responsable"]
        
        if data["responsable_number"] == "":
            responsable_number = DEFAULT_NUMBER
        else:
            responsable_number = data["responsable_number"]
        
        return Studant(name, age, address, responsable_name, responsable_number, data["sex"].lower())

    def is_from_class(self, classe: Classes):
        return self.classe == classe

    def json(self):
        j = {
            "id": self.get_id(),
            "name": self.name,
            "age": self.age,
            "address": self.address,
            "responsable": self.responsable_name,
            "number": self.responsable_number,
            "class": Classes.get_name(self.classe),
            "points": self.total_points,
            "sex": self.sex,
            "days_points": self.points_by_day
        }
        return j

    def get_id(self):
        """
        Retrieves the ID of the student.

        Returns:
            str: The ID of the student.
        """
        return str(self.id)
    
    def get_name(self):
        """
        Retrieves the name of the student.

        Returns:
            str: The name of the student.
        """
        return self.name
    
    def get_class(self):
        """
        Retrieves the class of the student.
        """
        return self.classe

    def get_gender(self):
        return self.sex

    def get_age(self):
        return self.age

class Camp:
    studants: dict[str, Studant] = {}
    
    new = 0

    def add_studant(self, data):
        studant = Studant.from_json(data)
        self.studants[studant.get_id()] = studant
        self.new += 1
        self.save()
        return studant.get_id()
    
    def get_all_from_classe(self, classe: Classes) -> list[dict[str, str | int]]:
        s_c = []
        for studant_id in self.studants:
            studant = self.get(studant_id)
            if studant:
                if studant.is_from_class(classe):
                    s_c.append(studant.json())
        
        return s_c
    
    def get_name_all_from_classe(self, classe: Classes) -> list[str]:
        s_c = []
        for studant_id in self.studants:
            studant = self.get(studant_id)
            if studant:
                if studant.is_from_class(classe):
                    s_c.append(studant.get_name())
        
        return s_c

    def get_by_scores(self, number = 30) -> list[dict[str, str | int]]:
        """
        Return a list of the top 30 best-scored students
        """
        # Sort the students by their points in descending order
        sorted_students = sorted(self.studants.values(), key=lambda x: x.total_points, reverse=True)

        # Return the top 30 students
        return [student.json() for student in sorted_students[:number]]

    def get_top_by_class(self, number=30) -> list[dict[str, str | int]]:
        """
        Returns the top N students from each class.

        Args:
            number (int): The number of students to return from each class.

        Returns:
            A dictionary where the keys are the class names and the values are lists of student dictionaries.
        """
        result = []
        for classe in Classes:
            students_in_class = [student for student in self.studants.values() if student.is_from_class(classe)]
            sorted_students = sorted(students_in_class, key=lambda x: x.total_points, reverse=True)
            result = result + [student.json() for student in sorted_students[:number]]
        return result

    def get_all(self):
        """
        Retrieves all students from the camp.
        """
        return [studant.json() for studant in self.studants.values()]

    def get(self, id):
        """
        Retrieves a student by their ID.

        Args:
            id: The ID of the student to retrieve.

        Returns:
            The student object if found, otherwise None.
        """
        try:
            return self.studants[id]
        except KeyError:
            return None
    
    def search_by_name(self, name) -> list[str]:
        """
        Searches for students by their name.
        """
        # Use a list comprehension to filter the students
        list = []
        for studant in self.studants.values():
            if name.lower() in studant.get_name().lower():
                list.append(studant.get_id())    
        return list 
    
    def add_point(self, id, points: dict):
        for point in points:
            points[point] = True
        student = self.get(id)
        if student:
            student.add_points(points)
        self.save()
    
    def save(self):
        """
        Saves the students to the file.
        """
        date = datetime.datetime.now().strftime("%d.%m.%Y")

        with open(f"engine/{date}.new", "wb") as file:
            pickle.dump(self.new, file)
        
        with open(f"engine/{date}.stat", "wb") as file:
            pickle.dump(self.stat(), file)
        
        with open("engine/database.camp", "wb") as file:
            pickle.dump(self.studants, file)
        
        with open("engine/database.json", "w") as file:
            f = {}
            for id in self.studants:
                f[id] = self.studants[id].json()
            json.dump(f, file, indent=4)
    
    def bigger_class(self):
        """
        Returns class with most students.
        """
        bigger_class = {}
        if (len(self.studants)) > 0:
            for studant in self.studants.values():
                if studant.get_class() in bigger_class:
                    bigger_class[studant.get_class()] += 1
                else:
                    bigger_class[studant.get_class()] = 1
            bigger = max(bigger_class, key=bigger_class.get) # type: ignore
            return Classes.get_name(bigger), bigger_class[bigger] 
        return "0-15", 0

    @staticmethod
    def reuse():
        """
        Reuses the database from the file.
        """
        camp = Camp()
        try:
            with open("engine/database.camp", "rb") as file:
                camp.studants = pickle.load(file)
        except FileNotFoundError:
            pass
        try:
            date = datetime.datetime.now().strftime("%d.%m.%Y")
            with open(f"engine/{date}.new", "rb") as file:
                camp.new = pickle.load(file)
        except FileNotFoundError:
            camp.new = 0
        return camp

    def stat(self):
        stat = {
            "total": len(self.studants),
            "new": self.new,
            "bigger": self.bigger_class(),
            "engaging": self.get_engaging(),
            "male_percentage": self.male_percentage(),
            "male_number": self.total_male(),
            "new_from_yesturday": self.percentage_on_yesturday(),
            "today": self.presence_today(),
            "point_mean": self.get_mean_point(),
            "age_mean": self.get_mean_age(),
            "students_points": self.get_top_by_class(NUMBER_OF_WINNER_BY_CLASS),
            "missing": self.get_missing_today()
        }
        return stat
    
    def percentage_on_yesturday(self):
        yesturday_new = 1

        try:
            date = datetime.datetime.now()
            yesterday = date - datetime.timedelta(days=1)
            file_name = yesterday.strftime("%d.%m.%Y")
            with open(f"engine/{file_name}.new", "rb") as file:
                yesturday_new = pickle.load(file)
        except FileNotFoundError:
            pass
        try:
            return self.new / yesturday_new
        except ZeroDivisionError:
            return 0
    
    def get_engaging(self):
        """
        This function return the total engaging of the students:
        Calculated Like this: Engaging = (Total actual point. point of every studant sum)/((Total Studants) * Len of Enum Points)
        """
        real_point = 0
        for studant in self.studants:
            real_point += self.studants[studant].len_points
        if len(self.studants) > 0:
            return real_point / (len(self.studants) * len(Point))
        else:
            return 0

    def male_percentage(self):
        if len(self.studants) > 0:
            return self.total_male() / len(self.studants)
        else:
            return 0

    def total_male(self):
        return sum(1 if studant.get_gender() == "male" else 0 for studant in self.studants.values())
    
    def presence_today(self):
        return sum(1 if self.studants[student].get_presence_today() else 0 for student in self.studants)

    def get_mean_point(self):
        try:
            return sum(self.studants[student].total_points for student in self.studants) / len(self.studants)
        except ZeroDivisionError:
            return 0
    
    def get_mean_age(self):
        try:
            return sum(self.studants[student].get_age() for student in self.studants)  / len(self.studants)
        except ZeroDivisionError:
            return 0
    
    def get_missing_today(self):
        p_yesturday = 0
        try:
            date = datetime.datetime.now()
            yesterday = date - datetime.timedelta(days=1)
            file_name = yesterday.strftime("%d.%m.%Y")
            with open(f"engine/{file_name}.stat", "rb") as file:
                p_yesturday = pickle.load(file)["today"]
        except FileNotFoundError:
            pass
        m = p_yesturday - self.presence_today() - self.new
        return m