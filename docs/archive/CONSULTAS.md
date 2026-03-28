select * from estudiantes;
select * from materias;
select * from asistencias;
select * from inscripciones;


## Ver historial de asistencias por materia
SELECT a.id AS asistencia_id,
a.session_id,
e.nombre_completo AS estudiante,
i.codigo_est,
a.timestamp,
a.ip_address
FROM asistencias a
JOIN estudiantes e ON e.id = a.estudiante_id
JOIN inscripciones i ON i.estudiante_id = a.estudiante_id AND i.materia_id = a.materia_id
JOIN materias m ON m.id = a.materia_id
WHERE m.nombre_materia = 'Arquitectura de Sistemas'
and m.grupo = 'G1'
ORDER BY a.timestamp DESC;


## Insertar un estudiante nuevo y luego asignarlo en inscripciones por id

INSERT INTO estudiantes (nombre_completo)
VALUES ('Santiago Chavarria Valencia'), ('John Erick Hoyos Giraldo'), ('Jheitson Felipe Jaramillo Vélez'), ('Santiago López Gómez'), ('Clark Esteban Martínez Laverde'), ('Gabriel Steven Martínez Muñóz'), ('Luis Fernando Morales Álvarez'), ('Juan José Pérez Vélez'), ('Dilan Santiago Rendón Taborda'), ('Nicolás Rodríguez Marmolejo'), ('Luis Fernando Usuga Higuita'), ('Jesús Andrés Vargas Zerpa'), ('Juan Diego Vasquez Castañeda');

WITH nuevos(nombre_completo, codigo_est) AS (
    VALUES
    ('Santiago Chavarria Valencia', 'EST-001'),
    ('John Erick Hoyos Giraldo', 'EST-002'),
    ('Jheitson Felipe Jaramillo Vélez', 'EST-003'),
    ('Santiago López Gómez', 'EST-004'),
    ('Clark Esteban Martínez Laverde', 'EST-005'),
    ('Gabriel Steven Martínez Muñóz', 'EST-006'),
    ('Luis Fernando Morales Álvarez', 'EST-007'),
    ('Juan José Pérez Vélez', 'EST-008'),
    ('Dilan Santiago Rendón Taborda', 'EST-009'),
    ('Nicolás Rodríguez Marmolejo', 'EST-010'),
    ('Luis Fernando Usuga Higuita', 'EST-011'),
    ('Jesús Andrés Vargas Zerpa', 'EST-012'),
    ('Juan Diego Vasquez Castañeda', 'EST-013')
)
INSERT OR IGNORE INTO inscripciones (estudiante_id, materia_id, codigo_est)
SELECT
    e.id,
    m.id,
    n.codigo_est
FROM nuevos n
JOIN estudiantes e ON e.nombre_completo = n.nombre_completo
JOIN materias m ON m.codigo_materia = 'IS024' AND m.grupo = 'G2';



  ## eliminar estudiantes de una materia incluyendo su inscripción, pero no del historial de asistencias
  SELECT * FROM asistencias
WHERE estudiante_id = 6
  AND materia_id = 2;