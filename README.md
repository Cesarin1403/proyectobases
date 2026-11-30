# TaskFlow: Sistema de Gestión de Proyectos Empresariales

Proyecto final de **Bases de Datos No Relacionales**, ITESO, otoño 2026.
Profesora: Ing. Ivanna Haro.

## Integrantes

Jaime Galván Mendoza  759023 
Cesar Alejandro Carpio Esparza  755949 

## ¿Qué es el proyecto?

TaskFlow es una aplicación de consola para empresas medianas que necesitan organizar sus proyectos, repartir las tareas entre sus empleados y darle seguimiento al trabajo. El proyecto solo hace consultas: los datos se cargan como datos de prueba y la aplicación los consulta desde un menú.

Usamos tres bases de datos, cada una para lo que mejor sabe hacer:

- **MongoDB:** guarda la información completa de cada proyecto y sus tareas en documentos flexibles. Sirve para buscar con filtros y hacer agregaciones, como contar tareas por estado o sumar presupuestos por departamento.
- **Cassandra:** guarda la bitácora en el tiempo: cambios de las tareas, actividad, comentarios y horas trabajadas. Sirve para consultar el historial por tarea, por empleado, por proyecto o por fecha.
- **Dgraph:** guarda las conexiones entre empleados, equipos, proyectos y tareas. Sirve para recorrer relaciones, como los integrantes de un equipo, las dependencias entre tareas o la cadena de jefes de un empleado.

Como somos un equipo de 2 personas, implementamos 6 requerimientos por cada base de datos, 18 en total, con autorización de la profesora.

## Estructura del repositorio

```
proyectobases/
├── Cassandra/
│   └── cassandra.py      tablas y consultas CQL
├── Mongo/
│   └── mongo.py          índices, esquema y consultas de MongoDB
├── Dgraph/
│   ├── schema.dql        esquema de Dgraph
│   └── dgraph.py         carga del esquema y consultas DQL
├── data/                 datos de prueba en CSV
├── connect.py            conexión a las tres bases de datos
├── populate.py           carga de los datos de prueba
├── main.py               menú de consultas
├── requirements.txt      librerías de Python
└── README.md
```

## Datos de prueba

Todos los datos están en la carpeta `data/` y usan los mismos ids en las tres bases.

| Archivo | Qué tiene | Base que lo usa |
|---|---|---|
| empleados.csv | 10 empleados con su puesto, correo y a quién reportan | MongoDB, Cassandra y Dgraph |
| proyectos.csv | 6 proyectos con departamento, gerente, fechas y presupuesto | MongoDB y Dgraph |
| tareas.csv | 24 tareas con estado, prioridad, fechas, etiquetas y responsable | MongoDB y Dgraph |
| equipos.csv | 3 equipos con su líder, integrantes y proyectos | Cassandra y Dgraph |
| dependencias.csv | qué tarea depende de cuál | Dgraph |
| cambios_tareas.csv | historial de cambios de las tareas | Cassandra |
| actividad.csv | actividad de los empleados en las tareas | Cassandra |
| horas.csv | horas trabajadas por día | Cassandra |
| comentarios.csv | comentarios en las tareas | Cassandra |
| tareas_completadas.csv | tareas terminadas por cada equipo | Cassandra |

## Cómo correr el proyecto

**1. Levantar las bases de datos con Docker**

```
docker run --name mongodb -d -p 27017:27017 mongo
docker run --name cassandra -d -p 9042:9042 cassandra
docker run --name dgraph -d -p 8080:8080 -p 9080:9080 dgraph/standalone:latest
```

Si los contenedores ya existen, solo se prenden con `docker start <nombre>`. Cassandra tiene que estar en el puerto 9042 y tarda como un minuto en arrancar.

Para ver el grafo en el navegador se puede prender Ratel, pero no es necesario para correr el proyecto:

```
docker run --name ratel -d -p 8000:8000 dgraph/ratel:latest
```

**2. Crear el ambiente virtual e instalar las librerías**

```
python3 -m venv ./venv
source venv/bin/activate
pip install -r requirements.txt
```

**3. Cargar los datos de prueba**

```
python3 populate.py
```

Borra lo que hubiera antes y vuelve a cargar todo. En MongoDB inserta los proyectos y tareas y crea los índices, en Cassandra crea las tablas e inserta los registros, y en Dgraph carga el esquema, crea los nodos y sus relaciones. Al terminar imprime:

```
MongoDB: 6 proyectos y 24 tareas
Cassandra: 35 cambios, 25 actividades, 25 registros de horas, 16 comentarios y 8 tareas completadas
Dgraph: 43 nodos y 75 relaciones
```

**4. Correr las consultas**

```
python3 main.py
```

Muestra el menú con las 18 consultas. Se elige el número de la consulta y se escriben los datos que pide. Para salir se usa la opción 0.

## Consultas

| Opción | Consulta | Base de datos | Datos para probarla |
|---|---|---|---|
| 1 | Historial de cambios de una tarea, los últimos 20 | Cassandra | TSK-0001 |
| 2 | Actividad de un empleado en un rango de fechas | Cassandra | EMP-003, 2026-10-01 a 2026-11-30 |
| 3 | Actividad de un proyecto en un día | Cassandra | PRJ-001, 2026-11-18 |
| 4 | Horas registradas por un empleado en un mes | Cassandra | EMP-003, 2026-11 |
| 5 | Últimos 10 comentarios de una tarea | Cassandra | TSK-0001 |
| 6 | Tareas completadas por un equipo en un rango de fechas | Cassandra | TEAM-01, 2025-01-01 a 2026-12-31 |
| 7 | Detalle completo de un proyecto con sus tareas | MongoDB | PRJ-001 |
| 8 | Tareas de un proyecto por estado y prioridad | MongoDB | PRJ-001, en progreso, alta |
| 9 | Tareas con una etiqueta | MongoDB | backend |
| 10 | Tareas vencidas de un proyecto | MongoDB | PRJ-001, 2026-11-25 |
| 11 | Conteo de tareas por estado de un proyecto, agregación | MongoDB | PRJ-001 |
| 12 | Presupuesto y número de proyectos por departamento, agregación | MongoDB | 2026 |
| 13 | Miembros de un equipo y sus tareas sin terminar | Dgraph | TEAM-01 |
| 14 | Dependencias directas de una tarea | Dgraph | TSK-0005 |
| 15 | Tareas afectadas por el retraso de una tarea, hasta 5 niveles | Dgraph | TSK-0003 |
| 16 | Carga de trabajo de los integrantes de un equipo | Dgraph | TEAM-02 |
| 17 | Equipos y líderes de un proyecto | Dgraph | PRJ-001 |
| 18 | Cadena de mando de un empleado | Dgraph | EMP-008 |

Las funciones de cada consulta están en `Cassandra/cassandra.py`, `Mongo/mongo.py` y `Dgraph/dgraph.py`, y en `main.py` se piden los datos y se imprimen los resultados.
