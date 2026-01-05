import uvicorn 
from fastapi import FastAPI, Path
from pydantic import BaseModel
#assigning app as a instance of Fastapi
app=FastAPI()

#now we need to create an end point
#for example amazon.com/create_user here create_user is end point
# GET,POST,POST,PUT

@app.get("/")
def index():
    return {"1": "one"}

#endpoint parameter, query parameter

students={
    1:{
        "name":"jhon",
        "age":12,
        "class": "year 7"
    }
}
#set in path gt,lt, gr, le
@app.get("/get-student/{student_id}")
def get_student(student_id: int= Path(description="id of the student you want to view")):
    return students[student_id]

#query parameter
#google.com/result?search=python

@app.get("/get-by-name")
def get_student(name: str):
    for student_id in students:
        if students[student_id]["name"]==name:
            return students[student_id]
    return {"Data": "not found"}
#to make query parameter optional make str=None
#non optional parameters must follow optional parameters

class Student(BaseModel):
    name: str
    age: int
    year: str

@app.post("/create-student/{student_id}")
def create_student(student_id : int, student : Student):
    if student_id in students:
        return {"error": "student exists"}
    
    students[student_id]=student
    print(students)
    return students[student_id]
print(students)


    