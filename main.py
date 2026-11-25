from datetime import datetime

from connect import get_mongo_db
from Mongo import mongo

mongo_client, db = get_mongo_db()


# MongoDB
def detalle_proyecto():
    project_id = input("Proyecto (ej. PRJ-001): ")
    proyecto = mongo.get_project_detail(db, project_id)
    print(proyecto)


def tareas_estado_prioridad():
    project_id = input("Proyecto (ej. PRJ-001): ")
    status = input("Estado (pendiente, en progreso, en revisión, terminada): ")
    priority = input("Prioridad (baja, media, alta): ")
    resultados = mongo.get_tasks_by_status_priority(db, project_id, status, priority)
    for doc in resultados:
        print(doc)


def tareas_por_etiqueta():
    tag = input("Etiqueta (ej. backend): ")
    resultados = mongo.get_tasks_by_tag(db, tag)
    for doc in resultados:
        print(doc)


def tareas_vencidas():
    project_id = input("Proyecto (ej. PRJ-001): ")
    fecha = input("Fecha de referencia (AAAA-MM-DD): ")
    reference_date = datetime.strptime(fecha, "%Y-%m-%d")
    resultados = mongo.get_overdue_tasks(db, project_id, reference_date)
    for doc in resultados:
        print(doc)


def conteo_por_estado():
    project_id = input("Proyecto (ej. PRJ-001): ")
    resultados = mongo.count_tasks_by_status(db, project_id)
    for doc in resultados:
        print(doc)


def presupuesto_por_departamento():
    year = int(input("Año (ej. 2026): "))
    resultados = mongo.get_budget_by_department(db, year)
    for doc in resultados:
        print(doc)


def pendiente():
    print("Esta consulta todavia no esta lista")


def menu():
    while True:
        print("""
========= TaskFlow =========
--- Cassandra ---
1. Historial de cambios de una tarea
2. Actividad de un empleado en un rango de fechas
3. Actividad de un proyecto en un dia
4. Horas registradas por un empleado en un mes
5. Ultimos comentarios de una tarea
6. Tareas completadas por un equipo en un rango de fechas
--- MongoDB ---
7. Detalle completo de un proyecto
8. Tareas de un proyecto por estado y prioridad
9. Tareas con una etiqueta
10. Tareas vencidas de un proyecto
11. Conteo de tareas por estado de un proyecto
12. Presupuesto y numero de proyectos por departamento
--- Dgraph ---
13. Miembros de un equipo y sus tareas en progreso
14. Dependencias directas de una tarea
15. Tareas afectadas por el retraso de una tarea
16. Carga de trabajo de los integrantes de un equipo
17. Equipos y lideres de un proyecto
18. Cadena de mando de un empleado
0. Salir
""")

        opcion = input("Opción: ")

        if opcion in ["1", "2", "3", "4", "5", "6"]:
            pendiente()
        elif opcion == "7":
            detalle_proyecto()
        elif opcion == "8":
            tareas_estado_prioridad()
        elif opcion == "9":
            tareas_por_etiqueta()
        elif opcion == "10":
            tareas_vencidas()
        elif opcion == "11":
            conteo_por_estado()
        elif opcion == "12":
            presupuesto_por_departamento()
        elif opcion in ["13", "14", "15", "16", "17", "18"]:
            pendiente()
        elif opcion == "0":
            print("Saliendo")
            mongo_client.close()
            break
        else:
            print("Opción inválida")


if __name__ == "__main__":
    menu()
