import json

import pydgraph


def create_schema(client):
    with open("Dgraph/schema.dql", encoding="utf-8") as fd:
        schema = fd.read()
    client.alter(pydgraph.Operation(schema=schema))


def get_team_members_tasks(client, team_id):
    query = """
    query q($team_id: string) {
        equipo(func: eq(team_id, $team_id)) {
            team_id
            team_name
            members {
                employee_id
                name
                role
                assigned_tasks @filter(NOT eq(status, "terminada")) {
                    task_id
                    title
                    status
                }
            }
        }
    }
    """
    res = client.txn(read_only=True).query(query, variables={'$team_id': team_id})
    return json.loads(res.json)


def get_task_dependencies(client, task_id):
    query = """
    query q($task_id: string) {
        tarea(func: eq(task_id, $task_id)) {
            task_id
            title
            depends_on {
                task_id
                title
                status
                assigned_to: ~assigned_tasks {
                    name
                }
            }
        }
    }
    """
    res = client.txn(read_only=True).query(query, variables={'$task_id': task_id})
    return json.loads(res.json)


def get_blocked_tasks(client, task_id):
    query = """
    query q($task_id: string) {
        tarea(func: eq(task_id, $task_id)) @recurse(depth: 6) {
            task_id
            title
            status
            ~depends_on
        }
    }
    """
    res = client.txn(read_only=True).query(query, variables={'$task_id': task_id})
    data = json.loads(res.json)

    afectadas = []
    vistas = []
    if len(data["tarea"]) == 0:
        return afectadas

    nivel = 1
    actuales = data["tarea"][0].get("~depends_on", [])
    while len(actuales) > 0 and nivel <= 5:
        siguientes = []
        for tarea in actuales:
            if tarea["task_id"] in vistas:
                continue
            vistas.append(tarea["task_id"])
            afectadas.append({
                "task_id": tarea["task_id"],
                "title": tarea["title"],
                "status": tarea["status"],
                "level": nivel
            })
            siguientes.extend(tarea.get("~depends_on", []))
        actuales = siguientes
        nivel += 1
    return afectadas


def get_team_workload(client, team_id):
    query = """
    query q($team_id: string) {
        var(func: eq(team_id, $team_id)) {
            members {
                activas as count(assigned_tasks @filter(eq(status, "pendiente") OR eq(status, "en progreso")))
            }
        }

        equipo(func: eq(team_id, $team_id)) {
            team_id
            team_name
            members(orderdesc: val(activas)) {
                employee_id
                name
                active_tasks_count: val(activas)
            }
        }
    }
    """
    res = client.txn(read_only=True).query(query, variables={'$team_id': team_id})
    return json.loads(res.json)


def get_project_teams(client, project_id):
    query = """
    query q($project_id: string) {
        proyecto(func: eq(project_id, $project_id)) {
            project_id
            name
            teams {
                team_id
                team_name
                leader {
                    employee_id
                    name
                }
                members_count: count(members)
            }
        }
    }
    """
    res = client.txn(read_only=True).query(query, variables={'$project_id': project_id})
    return json.loads(res.json)


def get_chain_of_command(client, employee_id):
    query = """
    query q($employee_id: string) {
        empleado(func: eq(employee_id, $employee_id)) @recurse(depth: 10) {
            employee_id
            name
            role
            reports_to
        }
    }
    """
    res = client.txn(read_only=True).query(query, variables={'$employee_id': employee_id})
    data = json.loads(res.json)

    jefes = []
    if len(data["empleado"]) == 0:
        return jefes

    nivel = 1
    jefe = data["empleado"][0].get("reports_to")
    while jefe:
        jefes.append({
            "employee_id": jefe["employee_id"],
            "name": jefe["name"],
            "role": jefe["role"],
            "level": nivel
        })
        jefe = jefe.get("reports_to")
        nivel += 1
    return jefes
