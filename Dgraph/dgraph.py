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
                assigned_tasks @filter(eq(status, "en progreso")) {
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
        tarea(func: eq(task_id, $task_id)) @recurse(depth: 5) {
            task_id
            title
            status
            ~depends_on
        }
    }
    """
    res = client.txn(read_only=True).query(query, variables={'$task_id': task_id})
    return json.loads(res.json)


def get_team_workload(client, team_id):
    query = """
    query q($team_id: string) {
        equipo(func: eq(team_id, $team_id)) {
            team_id
            team_name
            members {
                employee_id
                name
                active_tasks_count: count(assigned_tasks @filter(eq(status, "en progreso")))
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
        empleado(func: eq(employee_id, $employee_id)) @recurse(depth: 5) {
            employee_id
            name
            role
            reports_to
        }
    }
    """
    res = client.txn(read_only=True).query(query, variables={'$employee_id': employee_id})
    return json.loads(res.json)
