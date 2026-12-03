DEPARTMENT_DURATIONS = {
    "Accounting & Finance": 4,
    "Arabic & Islamic Studies": 4,
    "Arts and Social Sciences": 4,
    "Biological Sciences": 4,
    "Business Administration": 4,
    "Chemical Sciences": 4,
    "Cybersecurity": 4,
    "Economics": 4,
    "Environmental Health Sciences": 5,
    "Food Science": 4,
    "History International Studies": 4,
    "Information and Communication Technology": 4,
    "Islamic Law": 5,
    "Language & Linguistics": 4,
    "Library and Information Science": 4,
    "Mathematical & Computer Sciences": 4,
    "Mass Communication": 4,
    "Medical Laboratory Science": 5,
    "Nursing Science": 5,
    "Physics, Electronic & Earth Science": 4,
    "Physiotherapy": 6,
    "Political Science": 4,
    "Public & International Law": 5,
    "Public Administration": 4,
    "Public Health": 4,
    "Sociology & Criminology": 4,
    "Software Engineering": 4
}


def get_levels(department):
    duration = DEPARTMENT_DURATIONS.get(department)

    if duration is None:
        return []

    return [
        f"{year * 100} Level"
        for year in range(1, duration + 1)
    ]
    
    
    
    