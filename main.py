import json
from datetime import datetime

from connect import get_mongo_db, get_cassandra_session, get_dgraph_client
from Mongo import mongo
from Cassandra import cassandra
from Dgraph import dgraph

mongo_client, db = get_mongo_db()
cassandra_cluster, session = get_cassandra_session()
dgraph_stub, dgraph_client = get_dgraph_client()


# Cassandra
def historial_tarea():
    task_id = input("Tarea (ej. TSK-0001): ")
    resultados = cassandra.get_task_changes(session, task_id)
    for row in resultados:
        print(row)


def actividad_empleado():
    employee_id = input("Empleado (ej. EMP-003): ")
    inicio = input("Fecha inicial (AAAA-MM-DD): ")
    fin = input("Fecha final (AAAA-MM-DD): ")
    start = datetime.strptime(inicio, "%Y-%m-%d")
    end = datetime.strptime(fin + " 23:59", "%Y-%m-%d %H:%M")
    resultados = cassandra.get_employee_activity(session, employee_id, start, end)
    for row in resultados:
        print(row)


def actividad_proyecto_dia():
    project_id = input("Proyecto (ej. PRJ-001): ")
    dia = input("Día (AAAA-MM-DD): ")
    resultados = cassandra.get_project_activity_by_day(session, project_id, dia)
    for row in resultados:
        print(row)


def horas_empleado_mes():
    employee_id = input("Empleado (ej. EMP-003): ")
    mes = input("Mes (AAAA-MM): ")
    resultados = cassandra.get_employee_hours(session, employee_id, mes)
    for row in resultados:
        print(row)


def comentarios_tarea():
    task_id = input("Tarea (ej. TSK-0001): ")
    resultados = cassandra.get_task_comments(session, task_id)
    for row in resultados:
        print(row)


def completadas_equipo():
    team_id = input("Equipo (ej. TEAM-01): ")
    inicio = input("Fecha inicial (AAAA-MM-DD): ")
    fin = input("Fecha final (AAAA-MM-DD): ")
    start = datetime.strptime(inicio, "%Y-%m-%d")
    end = datetime.strptime(fin + " 23:59", "%Y-%m-%d %H:%M")
    resultados = cassandra.get_team_completed_tasks(session, team_id, start, end)
    for row in resultados:
        print(row)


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


# Dgraph
def miembros_equipo():
    team_id = input("Equipo (ej. TEAM-01): ")
    resultado = dgraph.get_team_members_tasks(dgraph_client, team_id)
    print(json.dumps(resultado, indent=2, ensure_ascii=False))


def dependencias_tarea():
    task_id = input("Tarea (ej. TSK-0005): ")
    resultado = dgraph.get_task_dependencies(dgraph_client, task_id)
    print(json.dumps(resultado, indent=2, ensure_ascii=False))


def tareas_bloqueadas():
    task_id = input("Tarea (ej. TSK-0003): ")
    resultado = dgraph.get_blocked_tasks(dgraph_client, task_id)
    print(json.dumps(resultado, indent=2, ensure_ascii=False))


def carga_trabajo():
    team_id = input("Equipo (ej. TEAM-01): ")
    resultado = dgraph.get_team_workload(dgraph_client, team_id)
    print(json.dumps(resultado, indent=2, ensure_ascii=False))


def equipos_proyecto():
    project_id = input("Proyecto (ej. PRJ-001): ")
    resultado = dgraph.get_project_teams(dgraph_client, project_id)
    print(json.dumps(resultado, indent=2, ensure_ascii=False))


def cadena_mando():
    employee_id = input("Empleado (ej. EMP-008): ")
    resultado = dgraph.get_chain_of_command(dgraph_client, employee_id)
    print(json.dumps(resultado, indent=2, ensure_ascii=False))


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

        if opcion == "1":
            historial_tarea()
        elif opcion == "2":
            actividad_empleado()
        elif opcion == "3":
            actividad_proyecto_dia()
        elif opcion == "4":
            horas_empleado_mes()
        elif opcion == "5":
            comentarios_tarea()
        elif opcion == "6":
            completadas_equipo()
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
        elif opcion == "13":
            miembros_equipo()
        elif opcion == "14":
            dependencias_tarea()
        elif opcion == "15":
            tareas_bloqueadas()
        elif opcion == "16":
            carga_trabajo()
        elif opcion == "17":
            equipos_proyecto()
        elif opcion == "18":
            cadena_mando()
        elif opcion == "0":
            print("Saliendo")
            mongo_client.close()
            cassandra_cluster.shutdown()
            dgraph_stub.close()
            break
        else:
            print("Opción inválida")


if __name__ == "__main__":
    menu()
