import sqlite3
from datetime import datetime

class EduConnect:
    def __init__(self, db_name="educonnect.db"):
        self.db_name = db_name
        self.init_db()

    def _connect(self):
        return sqlite3.connect(self.db_name)

    # 1. FUNCIÓN: Inicializar la base de datos y crear tablas
    def init_db(self):
        with self._connect() as conn:
            cursor = conn.cursor()
            # Tabla de Usuarios (Tutores y Estudiantes)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS usuarios (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    rol TEXT CHECK(rol IN ('estudiante', 'tutor')) NOT NULL,
                    materias TEXT
                )    ''')
            # Tabla de Tutorías (Clases)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tutorias (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tutor_id INTEGER,
                    estudiante_id INTEGER,
                    materia TEXT NOT NULL,
                    fecha_hora TEXT NOT NULL,
                    estado TEXT DEFAULT 'pendiente',
                    FOREIGN KEY(tutor_id) REFERENCES usuarios(id),
                    FOREIGN KEY(estudiante_id) REFERENCES usuarios(id)
                )    ''')
            # Tabla de Recursos Educativos
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS recursos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    titulo TEXT NOT NULL,
                    enlace TEXT NOT NULL,
                    materia TEXT NOT NULL,
                    autor_id INTEGER,
                    FOREIGN KEY(autor_id) REFERENCES usuarios(id)
                )    ''')
            conn.commit()

    # --- GESTIÓN DE USUARIOS ---

    # 2. FUNCIÓN: Registrar un usuario
    def registrar_usuario(self, nombre, email, rol, materias=""):
        try:
            with self._connect() as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO usuarios (nombre, email, rol, materias) VALUES (?, ?, ?, ?)",
                               (nombre, email, rol, materias))
                conn.commit()
                return f"Usuario '{nombre}' registrado con éxito como {rol}."
        except sqlite3.IntegrityError:
            return "Error: El correo electrónico ya está registrado."

    # 3. FUNCIÓN: Obtener perfil de usuario
    def obtener_usuario(self, usuario_id):
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,))
            return cursor.fetchone()

    # 4. FUNCIÓN: Listar todos los tutores
    def listar_tutores(self):
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, nombre, materias FROM usuarios WHERE rol = 'tutor'")
            return cursor.fetchall()

    # 5. FUNCIÓN: Listar todos los estudiantes
    def listar_estudiantes(self):
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, nombre FROM usuarios WHERE rol = 'estudiante'")
            return cursor.fetchall()

    # 6. FUNCIÓN: Actualizar materias de un tutor
    def actualizar_materias_tutor(self, tutor_id, nuevas_materias):
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE usuarios SET materias = ? WHERE id = ? AND rol = 'tutor'", (nuevas_materias, tutor_id))
            conn.commit()
            return "Materias actualizadas correctamente."

    # 7. FUNCIÓN: Eliminar un usuario del sistema
    def eliminar_usuario(self, usuario_id):
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM usuarios WHERE id = ?", (usuario_id,))
            conn.commit()
            return f"Usuario con ID {usuario_id} eliminado."

    # --- GESTIÓN DE TUTORÍAS (CLASES) ---

    # 8. FUNCIÓN: Solicitar/Agendar una tutoría
    def agendar_tutoria(self, tutor_id, estudiante_id, materia, fecha_hora):
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO tutorias (tutor_id, estudiante_id, materia, fecha_hora) VALUES (?, ?, ?, ?)",
                           (tutor_id, estudiante_id, materia, fecha_hora))
            conn.commit()
            return "Tutoría agendada con éxito (Pendiente de confirmación)."

    # 9. FUNCIÓN: Aceptar una tutoría (por el tutor)
    def aceptar_tutoria(self, tutoria_id):
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE tutorias SET estado = 'aceptada' WHERE id = ?", (tutoria_id,))
            conn.commit()
            return f"Tutoría {tutoria_id} aceptada."

    # 10. FUNCIÓN: Cancelar una tutoría
    def cancelar_tutoria(self, tutoria_id):
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE tutorias SET estado = 'cancelada' WHERE id = ?", (tutoria_id,))
            conn.commit()
            return f"Tutoría {tutoria_id} cancelada."

    # 11. FUNCIÓN: Marcar tutoría como completada
    def completar_tutoria(self, tutoria_id):
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE tutorias SET estado = 'completada' WHERE id = ?", (tutoria_id,))
            conn.commit()
            return f"Tutoría {tutoria_id} completada con éxito."

    # 12. FUNCIÓN: Ver la agenda de un tutor
    def ver_agenda_tutor(self, tutor_id):
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT t.id, u.nombre, t.materia, t.fecha_hora, t.estado 
                FROM tutorias t JOIN usuarios u ON t.estudiante_id = u.id 
                WHERE t.tutor_id = ?""", (tutor_id,))
            return cursor.fetchall()

    # 13. FUNCIÓN: Ver las clases de un estudiante
    def ver_clases_estudiante(self, estudiante_id):
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT t.id, u.nombre, t.materia, t.fecha_hora, t.estado 
                FROM tutorias t JOIN usuarios u ON t.tutor_id = u.id 
                WHERE t.estudiante_id = ?""", (estudiante_id,))
            return cursor.fetchall()

    # 14. FUNCIÓN: Buscar tutorías por materia
    def buscar_tutorias_por_materia(self, materia):
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM tutorias WHERE materia LIKE ?", (f"%{materia}%",))
            return cursor.fetchall()

    # --- BANCO DE RECURSOS COMPARTIDOS ---

    # 15. FUNCIÓN: Subir/Compartir un recurso educativo (PDF, link, etc.)
    def subir_recurso(self, titulo, enlace, materia, autor_id):
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO recursos (titulo, enlace, materia, autor_id) VALUES (?, ?, ?, ?)",
                           (titulo, enlace, materia, autor_id))
            conn.commit()
            return f"Recurso '{titulo}' compartido con la comunidad."

    # 16. FUNCIÓN: Listar todos los recursos disponibles
    def listar_recursos(self):
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT r.id, r.titulo, r.enlace, r.materia, u.nombre FROM recursos r JOIN usuarios u ON r.autor_id = u.id")
            return cursor.fetchall()

    # 17. FUNCIÓN: Buscar recursos por materia
    def buscar_recursos_por_materia(self, materia):
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM recursos WHERE materia LIKE ?", (f"%{materia}%",))
            return cursor.fetchall()

    # 18. FUNCIÓN: Eliminar un recurso obsoleto
    def eliminar_recurso(self, recurso_id):
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM recursos WHERE id = ?", (recurso_id,))
            conn.commit()
            return f"Recurso {recurso_id} eliminado."

    # --- ESTADÍSTICAS E IMPACTO SOCIAL ---

    # 19. FUNCIÓN: Contar total de horas de ayuda o tutorías completadas
    def obtener_total_tutorias_exitosas(self):
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM tutorias WHERE estado = 'completada'")
            return cursor.fetchone()[0]

    # 20. FUNCIÓN: Reporte general del impacto del proyecto
    def generar_reporte_impacto(self):
        with self._connect() as conn:
            cursor = conn.cursor()
            tutores = cursor.execute("SELECT COUNT(*) FROM usuarios WHERE rol = 'tutor'").fetchone()[0]
            estudiantes = cursor.execute("SELECT COUNT(*) FROM usuarios WHERE rol = 'estudiante'").fetchone()[0]
            completadas = self.obtener_total_tutorias_exitosas()
            recursos = cursor.execute("SELECT COUNT(*) FROM recursos").fetchone()[0]
            
            return {
                "Tutores Voluntarios": tutores,
                "Estudiantes Beneficiados": estudiantes,
                "Clases Dictadas exitosamente": completadas,
                "Materiales Compartidos": recursos
            }

# --- PRUEBA DE FUNCIONAMIENTO COMPLETO ---
if __name__ == "__main__":
    # Instanciamos el sistema
    app = EduConnect("comunidad.db")
    print("¡Sistema inicializado!")

    # Ejecución en cadena para demostrar que todo funciona debidamente:
    print("\n--- 1. Registrando Usuarios ---")
    print(app.registrar_usuario("Carlos Gómez", "carlos@tutor.com", "tutor", "Matemáticas, Física"))
    print(app.registrar_usuario("Ana López", "ana@estudiante.com", "estudiante"))
    print(app.registrar_usuario("Profe Juan", "juan@tutor.com", "tutor", "Historia"))

    print("\n--- 2. Listando Tutores Disponibles ---")
    print(app.listar_tutores())

    print("\n--- 3. Agendando y Gestionando Tutorías ---")
    # Carlos (ID 1) le dará clases a Ana (ID 2)
    print(app.agendar_tutoria(tutor_id=1, estudiante_id=2, materia="Matemáticas", fecha_hora="2026-06-15 16:00"))
    
    # Supongamos que la tutoría creada tiene ID 1, el tutor la acepta
    print(app.aceptar_tutoria(tutoria_id=1))
    
    # Termina la clase y se marca como completada
    print(app.completar_tutoria(tutoria_id=1))

    print("\n--- 4. Compartiendo Material Educativo ---")
    print(app.subir_recurso("Álgebra Básica para Todos", "https://ejemplo.org/algebra", "Matemáticas", autor_id=1))

    print("\n--- 5. Ver Recursos de Matemáticas ---")
    print(app.buscar_recursos_por_materia("Matemáticas"))

    print("\n--- 6. REPORTE DE IMPACTO SOCIAL ---")
    reporte = app.generar_reporte_impacto()
    for clave, valor in reporte.items():
        print(f"{clave}: {valor}")