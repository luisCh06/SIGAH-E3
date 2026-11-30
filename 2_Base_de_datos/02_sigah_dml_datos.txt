-- ============================================================
-- SIGAH - Script DML de datos iniciales y de prueba
-- Contraseña de todos los usuarios de prueba: Sigah2026*
-- ============================================================
USE sigah;

-- ROLES (uno por actor del modelo de procesos) + administrador
INSERT INTO rol (nombre, descripcion) VALUES
('ADMIN','Administrador del sistema'),
('RECEPCIONISTA','Registro y admisión de pacientes'),
('ENFERMERO','Triaje y signos vitales'),
('MEDICO','Consulta, diagnóstico y destino'),
('LABORATORIO','Procesamiento de muestras y resultados'),
('FARMACEUTICO','Validación y dispensación de recetas'),
('HOSPITALIZACION','Camas y tratamiento'),
('CITAS','Agenda de citas de control'),
('AMBULANCIA','Recepción de emergencias'),
('MORGUE','Gestión de morgue');

-- USUARIOS DE PRUEBA
INSERT INTO usuario (id_rol, nombre, apellido, username, clave_hash) VALUES
(1,'Administrador','SIGAH','admin','$2y$10$WYM20HOtJtkhGj/8nf94R.CgMK3ip0wZajujh.aY7YSop4vc49ruC'),
(2,'Rosa','Vergara','recepcion','$2y$10$WYM20HOtJtkhGj/8nf94R.CgMK3ip0wZajujh.aY7YSop4vc49ruC'),
(3,'Marta','Quintero','enfermera','$2y$10$WYM20HOtJtkhGj/8nf94R.CgMK3ip0wZajujh.aY7YSop4vc49ruC'),
(4,'Carlos','Batista','medico','$2y$10$WYM20HOtJtkhGj/8nf94R.CgMK3ip0wZajujh.aY7YSop4vc49ruC'),
(5,'Luis','Rodríguez','laboratorio','$2y$10$WYM20HOtJtkhGj/8nf94R.CgMK3ip0wZajujh.aY7YSop4vc49ruC'),
(6,'Ana','Pinzón','farmacia','$2y$10$WYM20HOtJtkhGj/8nf94R.CgMK3ip0wZajujh.aY7YSop4vc49ruC'),
(7,'Jorge','Salazar','hospital','$2y$10$WYM20HOtJtkhGj/8nf94R.CgMK3ip0wZajujh.aY7YSop4vc49ruC'),
(8,'Elena','Moreno','citas','$2y$10$WYM20HOtJtkhGj/8nf94R.CgMK3ip0wZajujh.aY7YSop4vc49ruC'),
(9,'Pedro','Castillo','ambulancia','$2y$10$WYM20HOtJtkhGj/8nf94R.CgMK3ip0wZajujh.aY7YSop4vc49ruC'),
(10,'Sofía','Araúz','morgue','$2y$10$WYM20HOtJtkhGj/8nf94R.CgMK3ip0wZajujh.aY7YSop4vc49ruC');

-- CAMAS
INSERT INTO cama (codigo, sala, estado) VALUES
('A-01','Medicina Interna','DISPONIBLE'),('A-02','Medicina Interna','DISPONIBLE'),
('A-03','Medicina Interna','DISPONIBLE'),('B-01','Cirugía','DISPONIBLE'),
('B-02','Cirugía','DISPONIBLE'),('C-01','Pediatría','DISPONIBLE'),
('C-02','Pediatría','MANTENIMIENTO');

-- PACIENTES + EXPEDIENTES de prueba
INSERT INTO paciente (cedula,nombre,apellido,fecha_nacimiento,sexo,telefono,direccion,contacto_emergencia,registrado_por) VALUES
('8-123-456','María','González','1985-03-14','F','6000-1111','Chitré, Herrera','José González 6000-2222',2),
('8-765-4321','Juan','Pérez','1972-11-02','M','6000-3333','Panamá, San Miguelito','Ana Pérez 6000-4444',2),
('4-111-222','Lucía','Mendoza','1999-07-21','F','6000-5555','David, Chiriquí','Rita Mendoza 6000-6666',2);
INSERT INTO expediente_clinico (id_paciente,num_expediente,grupo_sanguineo,alergias) VALUES
(1,'EXP-000001','O+','Penicilina'),(2,'EXP-000002','A+','Ninguna conocida');

-- EJEMPLO DE FLUJO COMPLETO (turno -> triaje -> orden -> muestra -> resultado -> consulta -> receta)
INSERT INTO turno (id_paciente,numero_turno,prioridad,estado,fecha_turno) VALUES (1,1,'NORMAL','EN_CONSULTA',CURDATE());
INSERT INTO brazalete (id_turno,codigo) VALUES (1,CONCAT('BRZ-',DATE_FORMAT(NOW(),'%Y%m%d'),'-0001'));
INSERT INTO signos_vitales (id_turno,id_enfermero,presion_sistolica,presion_diastolica,frecuencia_cardiaca,temperatura,saturacion_o2,peso_kg)
VALUES (1,3,130,85,88,37.8,96,68.5);
INSERT INTO orden_examen (id_turno,id_solicitante,tipo_examen,estado,enviada_en) VALUES (1,3,'Hemograma completo','RESULTADO_CARGADO',NOW());
INSERT INTO muestra (id_orden,id_laboratorista,tipo_muestra,estado) VALUES (1,5,'Sangre venosa','PROCESADA');
INSERT INTO resultado_lab (id_muestra,parametro,valor,unidad,rango_referencia) VALUES
(1,'Hemoglobina','13.2','g/dL','12.0-16.0'),(1,'Leucocitos','11.5','10^3/uL','4.0-11.0');
INSERT INTO consulta (id_turno,id_medico,motivo,destino) VALUES (1,4,'Fiebre y malestar general','ALTA');
INSERT INTO diagnostico (id_consulta,codigo_cie10,descripcion) VALUES (1,'J06.9','Infección aguda de vías respiratorias superiores');
INSERT INTO receta (id_consulta,medicamento,dosis,cantidad) VALUES (1,'Acetaminofén 500 mg','1 tableta cada 8 horas por 5 días',15);
INSERT INTO notificacion (id_rol_dest,id_turno,mensaje) VALUES (4,1,'Resultados de laboratorio disponibles para el turno 1');

-- ============================================================
-- EJEMPLOS DML (INSERT / UPDATE / DELETE / SELECT) por módulo
-- ============================================================
-- INSERT (RF-01): registrar paciente
-- INSERT INTO paciente (cedula,nombre,apellido,fecha_nacimiento,sexo) VALUES ('9-999-999','Ejemplo','Prueba','1990-01-01','M');
-- SELECT (RF-02): verificar existencia de expediente
-- SELECT e.num_expediente FROM paciente p JOIN expediente_clinico e ON e.id_paciente=p.id_paciente WHERE p.cedula='8-123-456';
-- UPDATE (RF-09): cambiar estado de orden al cargar resultado
-- UPDATE orden_examen SET estado='RESULTADO_CARGADO' WHERE id_orden=1;
-- DELETE (RF-15): cancelar (eliminar) una cita
-- DELETE FROM cita_control WHERE id_cita=1 AND estado='PROGRAMADA';
