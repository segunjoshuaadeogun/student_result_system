# Student Result Management System

**Author:** Adeogun Segun Joshua  
**Matriculation Number:** 24/sci01/012

A menu-driven Python application for registering students, recording five subject scores, calculating totals/averages/grades, generating reports, and storing data persistently in JSON.

## Features

- Add, view, search, update, and delete student records
- Record and update scores for Mathematics, English Language, Physics, Chemistry, and Biology
- Calculate total score, average, letter grade, and completion status
- Rank students by average, list students by name, and show class statistics
- Generate a full text report and export results to CSV
- Validate student ID, names, gender, dates, and scores
- Save and load data automatically using `data/students.json`
- Use only the Python Standard Library

## Project Structure

```text
student_result_system/
├── main.py
├── student.py
├── results.py
├── storage.py
├── reports.py
├── data/
│   └── students.json
├── reports/
├── .gitignore
└── README.md
```

## How to Run

1. Install Python 3.9 or newer.
2. Open a terminal in the `student_result_system` folder.
3. Run:

```bash
python main.py
```

On Windows, `py main.py` may also be used.

## Menu Guide

### Student Management

- Add a new student
- View all registered students
- Search by Student ID or name
- Update student information
- Delete a student record

### Results and Scores

- Record all five subject scores
- Update one subject score
- View an individual report card

### Reports and Analysis

- Rank all students by average score
- List students by name
- Show highest total, lowest total, highest average, lowest average, and class average
- Save a full text report
- Export results to CSV

Generated files are saved in the `reports/` folder.

## Grading Policy

| Average | Grade |
|--------:|:-----:|
| 80 - 100 | A |
| 70 - 79.99 | B |
| 60 - 69.99 | C |
| 50 - 59.99 | D |
| 0 - 49.99 | F |

Each subject score must be between 0 and 100. The average is calculated over the five fixed subjects. A student with missing subjects is marked `Incomplete`.

## Student ID Rules

A Student ID must be 3 to 20 characters long and may contain letters, numbers, `/`, and `-`. It must start with a letter or number. Example: `24/SCI01/012`.

## Data Storage

Student data is stored in `data/students.json` in this format:

```json
{
  "version": 1,
  "students": [
    {
      "student_id": "24/SCI01/012",
      "full_name": "Adeogun Segun Joshua",
      "class_form": "JSS 3",
      "gender": "Male",
      "date_of_birth": "2008-01-01",
      "scores": {
        "Mathematics": {
          "value": 88.0,
          "recorded_at": "2026-11-28T10:30:00"
        }
      }
    }
  ]
}
```

If the file does not exist, the application starts with an empty student list and creates the file when data is saved. If the file exists but is invalid, the application warns the user and avoids overwriting it.

## Python Concepts Demonstrated

- Variables, data types, and type conversion
- `if` / `elif` / `else`, `for`, and `while` control flow
- Lists, tuples, and dictionaries
- Functions with parameters and return values
- Sorting with `sorted`
- `try` / `except` / `else` / `finally`
- Reading and writing JSON and CSV files
- Modules and packages
- Object-Oriented Programming through the `Student` class and `StudentStore` class
- Dates and times through `datetime`
- Regular expressions for Student ID validation
- Standard Library modules such as `os`, `json`, `csv`, `re`, `pathlib`, and `datetime`

## Uploading to GitHub

```bash
git init
git add .
git commit -m "Add Student Result Management System"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repository>.git
git push -u origin main
```
