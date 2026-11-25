import csv
from datetime import datetime

from connect import get_mongo_db
from Mongo.mongo import create_indexes


def leer_csv(nombre):
    with open(f"data/{nombre}", encoding="utf-8") as fd:
        return list(csv.DictReader(fd))


def cargar_mongo():
    client, db = get_mongo_db()

    db.projects.delete_many({})
    db.tasks.delete_many({})

    empleados = {}
    for empleado in leer_csv("empleados.csv"):
        empleados[empleado["employee_id"]] = empleado

    proyectos = []
    nombres_proyectos = {}
    for proyecto in leer_csv("proyectos.csv"):
        gerente = empleados[proyecto["manager_id"]]
        del proyecto["manager_id"]
        proyecto["manager"] = {
            "employee_id": gerente["employee_id"],
            "name": gerente["name"],
            "email": gerente["email"]
        }
        proyecto["start_date"] = datetime.strptime(proyecto["start_date"], "%Y-%m-%d")
        proyecto["end_date"] = datetime.strptime(proyecto["end_date"], "%Y-%m-%d")
        proyecto["budget"] = float(proyecto["budget"])
        nombres_proyectos[proyecto["project_id"]] = proyecto["name"]
        proyectos.append(proyecto)

    tareas = []
    for tarea in leer_csv("tareas.csv"):
        responsable = empleados[tarea["assigned_to"]]
        tarea["project_name"] = nombres_proyectos[tarea["project_id"]]
        tarea["tags"] = tarea["tags"].split("/")
        tarea["assigned_to"] = {
            "employee_id": responsable["employee_id"],
            "name": responsable["name"]
        }
        tarea["due_date"] = datetime.strptime(tarea["due_date"], "%Y-%m-%d")
        tarea["created_at"] = datetime.strptime(tarea["created_at"], "%Y-%m-%d")
        tarea["estimated_hours"] = int(tarea["estimated_hours"])
        tareas.append(tarea)

    db.projects.insert_many(proyectos)
    db.tasks.insert_many(tareas)
    create_indexes(db)

    print(f"MongoDB: {db.projects.count_documents({})} proyectos y {db.tasks.count_documents({})} tareas")
    client.close()


if __name__ == "__main__":
    cargar_mongo()
