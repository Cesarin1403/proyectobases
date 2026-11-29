import csv
import uuid
from datetime import datetime
from decimal import Decimal

import pydgraph

from connect import get_mongo_db, get_cassandra_session, get_dgraph_client
from Mongo.mongo import create_indexes
from Cassandra.cassandra import CREATE_TABLES, create_schema, insert_rows, year_month
from Dgraph import dgraph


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


def cargar_cassandra():
    cluster, session = get_cassandra_session()
    create_schema(session)

    for tabla in CREATE_TABLES:
        session.execute(f"TRUNCATE {tabla}")

    nombres = {}
    for empleado in leer_csv("empleados.csv"):
        nombres[empleado["employee_id"]] = empleado["name"]

    cambios = []
    for cambio in leer_csv("cambios_tareas.csv"):
        cambio["change_timestamp"] = datetime.strptime(cambio["change_timestamp"], "%Y-%m-%d %H:%M")
        cambio["change_id"] = uuid.uuid4()
        cambios.append(cambio)

    actividad_empleado = []
    actividad_proyecto = []
    for actividad in leer_csv("actividad.csv"):
        fecha = datetime.strptime(actividad["activity_timestamp"], "%Y-%m-%d %H:%M")
        actividad["activity_timestamp"] = fecha
        actividad["activity_id"] = uuid.uuid4()

        por_empleado = dict(actividad)
        por_empleado["year_month"] = year_month(fecha)
        actividad_empleado.append(por_empleado)

        por_proyecto = dict(actividad)
        por_proyecto["activity_date"] = fecha.strftime("%Y-%m-%d")
        actividad_proyecto.append(por_proyecto)

    horas = []
    for registro in leer_csv("horas.csv"):
        fecha = datetime.strptime(registro["log_date"], "%Y-%m-%d")
        registro["log_date"] = fecha
        registro["year_month"] = year_month(fecha)
        registro["log_id"] = uuid.uuid4()
        registro["hours_worked"] = Decimal(registro["hours_worked"])
        horas.append(registro)

    comentarios = []
    for comentario in leer_csv("comentarios.csv"):
        comentario["comment_timestamp"] = datetime.strptime(comentario["comment_timestamp"], "%Y-%m-%d %H:%M")
        comentario["comment_id"] = uuid.uuid4()
        comentario["employee_name"] = nombres[comentario["employee_id"]]
        comentarios.append(comentario)

    completadas = []
    for tarea in leer_csv("tareas_completadas.csv"):
        tarea["completed_at"] = datetime.strptime(tarea["completed_at"], "%Y-%m-%d %H:%M")
        completadas.append(tarea)

    total_cambios = insert_rows(session, "task_changes_by_task", cambios)
    total_actividad = insert_rows(session, "activity_by_employee_month", actividad_empleado)
    insert_rows(session, "activity_by_project_day", actividad_proyecto)
    total_horas = insert_rows(session, "hours_by_employee_month", horas)
    total_comentarios = insert_rows(session, "comments_by_task", comentarios)
    total_completadas = insert_rows(session, "completed_tasks_by_team", completadas)

    print(f"Cassandra: {total_cambios} cambios, {total_actividad} actividades, {total_horas} registros de horas, "
          f"{total_comentarios} comentarios y {total_completadas} tareas completadas")
    cluster.shutdown()


def cargar_dgraph():
    stub, client = get_dgraph_client()

    client.alter(pydgraph.Operation(drop_all=True))
    dgraph.create_schema(client)

    empleados = leer_csv("empleados.csv")
    equipos = leer_csv("equipos.csv")
    proyectos = leer_csv("proyectos.csv")
    tareas = leer_csv("tareas.csv")

    nodos = []
    for empleado in empleados:
        nodos.append({
            "uid": "_:" + empleado["employee_id"],
            "dgraph.type": "Employee",
            "employee_id": empleado["employee_id"],
            "name": empleado["name"],
            "role": empleado["role"],
            "email": empleado["email"]
        })

    for equipo in equipos:
        nodos.append({
            "uid": "_:" + equipo["team_id"],
            "dgraph.type": "Team",
            "team_id": equipo["team_id"],
            "team_name": equipo["team_name"]
        })

    for proyecto in proyectos:
        nodos.append({
            "uid": "_:" + proyecto["project_id"],
            "dgraph.type": "Project",
            "project_id": proyecto["project_id"],
            "name": proyecto["name"],
            "status": proyecto["status"]
        })

    for tarea in tareas:
        nodos.append({
            "uid": "_:" + tarea["task_id"],
            "dgraph.type": "Task",
            "task_id": tarea["task_id"],
            "title": tarea["title"],
            "status": tarea["status"],
            "priority": tarea["priority"],
            "due_date": tarea["due_date"]
        })

    txn = client.txn()
    try:
        res = txn.mutate(set_obj=nodos)
        txn.commit()
        uids = res.uids
    finally:
        txn.discard()

    relaciones = []
    for empleado in empleados:
        if empleado["reports_to"] != "":
            relaciones.append((empleado["employee_id"], "reports_to", empleado["reports_to"]))

    for equipo in equipos:
        relaciones.append((equipo["team_id"], "leader", equipo["leader_id"]))
        for miembro in equipo["members"].split("/"):
            relaciones.append((equipo["team_id"], "members", miembro))
        for proyecto in equipo["projects"].split("/"):
            relaciones.append((proyecto, "teams", equipo["team_id"]))

    for tarea in tareas:
        relaciones.append((tarea["assigned_to"], "assigned_tasks", tarea["task_id"]))

    for dependencia in leer_csv("dependencias.csv"):
        relaciones.append((dependencia["task_id"], "depends_on", dependencia["depends_on"]))

    txn = client.txn()
    try:
        for origen, relacion, destino in relaciones:
            txn.mutate(set_obj={
                "uid": uids[origen],
                relacion: {
                    "uid": uids[destino]
                }
            })
        txn.commit()
    finally:
        txn.discard()

    print(f"Dgraph: {len(nodos)} nodos y {len(relaciones)} relaciones")
    stub.close()


if __name__ == "__main__":
    cargar_mongo()
    cargar_cassandra()
    cargar_dgraph()
