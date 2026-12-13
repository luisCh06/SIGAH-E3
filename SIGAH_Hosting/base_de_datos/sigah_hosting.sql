-- SIGAH: estructura + datos iniciales para HOSTING (importar dentro de la base de datos que le da el hosting)
SET NAMES utf8mb4; SET FOREIGN_KEY_CHECKS=0;
-- ============================================================
-- SIGAH - Sistema de Información para la Gestión de Procesos
-- de Atención Hospitalaria
-- Script DDL (Data Definition Language) - MySQL / MariaDB
-- ============================================================

-- ---------- Seguridad (RBAC) ----------
CREATE TABLE rol (
  id_rol        INT AUTO_INCREMENT PRIMARY KEY,
  nombre        VARCHAR(40) NOT NULL UNIQUE,
  descripcion   VARCHAR(120)
) ENGINE=InnoDB;

CREATE TABLE usuario (
  id_usuario    INT AUTO_INCREMENT PRIMARY KEY,
  id_rol        INT NOT NULL,
  nombre        VARCHAR(80) NOT NULL,
  apellido      VARCHAR(80) NOT NULL,
  username      VARCHAR(40) NOT NULL UNIQUE,
  clave_hash    VARCHAR(255) NOT NULL,
  activo        TINYINT(1) NOT NULL DEFAULT 1,
  creado_en     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_usuario_rol FOREIGN KEY (id_rol) REFERENCES rol(id_rol)
) ENGINE=InnoDB;

-- ---------- Recepción (RF-01..RF-04) ----------
CREATE TABLE paciente (
  id_paciente      INT AUTO_INCREMENT PRIMARY KEY,
  cedula           VARCHAR(20) NOT NULL UNIQUE,
  nombre           VARCHAR(80) NOT NULL,
  apellido         VARCHAR(80) NOT NULL,
  fecha_nacimiento DATE NOT NULL,
  sexo             ENUM('M','F') NOT NULL,
  telefono         VARCHAR(20),
  direccion        VARCHAR(200),
  contacto_emergencia VARCHAR(100),
  registrado_por   INT,
  creado_en        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_paciente_usuario FOREIGN KEY (registrado_por) REFERENCES usuario(id_usuario)
) ENGINE=InnoDB;

CREATE TABLE expediente_clinico (
  id_expediente    INT AUTO_INCREMENT PRIMARY KEY,
  id_paciente      INT NOT NULL UNIQUE,   -- un solo expediente por paciente (DRT-03)
  num_expediente   VARCHAR(20) NOT NULL UNIQUE,
  grupo_sanguineo  VARCHAR(5),
  alergias         VARCHAR(200),
  antecedentes     TEXT,
  creado_en        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_exp_paciente FOREIGN KEY (id_paciente) REFERENCES paciente(id_paciente)
) ENGINE=InnoDB;

CREATE TABLE turno (
  id_turno       INT AUTO_INCREMENT PRIMARY KEY,
  id_paciente    INT NOT NULL,
  numero_turno   INT NOT NULL,
  prioridad      ENUM('NORMAL','URGENTE') NOT NULL DEFAULT 'NORMAL',
  estado         ENUM('EN_ESPERA','EN_TRIAJE','EN_LABORATORIO','EN_CONSULTA','FINALIZADO') NOT NULL DEFAULT 'EN_ESPERA',
  fecha_turno    DATE NOT NULL,
  hora_emision   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_turno_dia (fecha_turno, numero_turno),
  CONSTRAINT fk_turno_paciente FOREIGN KEY (id_paciente) REFERENCES paciente(id_paciente)
) ENGINE=InnoDB;

CREATE TABLE brazalete (
  id_brazalete   INT AUTO_INCREMENT PRIMARY KEY,
  id_turno       INT NOT NULL UNIQUE,
  codigo         VARCHAR(30) NOT NULL UNIQUE,
  emitido_en     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_braz_turno FOREIGN KEY (id_turno) REFERENCES turno(id_turno)
) ENGINE=InnoDB;

-- ---------- Triaje y consulta (RF-05, RF-06, RF-11, RF-12) ----------
CREATE TABLE signos_vitales (
  id_signos      INT AUTO_INCREMENT PRIMARY KEY,
  id_turno       INT NOT NULL,
  id_enfermero   INT NOT NULL,
  presion_sistolica  SMALLINT NOT NULL,
  presion_diastolica SMALLINT NOT NULL,
  frecuencia_cardiaca SMALLINT NOT NULL,
  temperatura    DECIMAL(4,1) NOT NULL,
  saturacion_o2  SMALLINT,
  peso_kg        DECIMAL(5,1),
  observaciones  VARCHAR(250),
  registrado_en  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_sv_turno FOREIGN KEY (id_turno) REFERENCES turno(id_turno),
  CONSTRAINT fk_sv_enf   FOREIGN KEY (id_enfermero) REFERENCES usuario(id_usuario),
  CONSTRAINT ck_sv_temp CHECK (temperatura BETWEEN 25 AND 45)
) ENGINE=InnoDB;

CREATE TABLE consulta (
  id_consulta    INT AUTO_INCREMENT PRIMARY KEY,
  id_turno       INT NOT NULL UNIQUE,
  id_medico      INT NOT NULL,
  motivo         VARCHAR(250),
  destino        ENUM('ALTA','HOSPITALIZACION','CITA_CONTROL','FALLECIMIENTO'),
  fecha_consulta DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_cons_turno FOREIGN KEY (id_turno) REFERENCES turno(id_turno),
  CONSTRAINT fk_cons_med   FOREIGN KEY (id_medico) REFERENCES usuario(id_usuario)
) ENGINE=InnoDB;

CREATE TABLE diagnostico (
  id_diagnostico INT AUTO_INCREMENT PRIMARY KEY,
  id_consulta    INT NOT NULL,
  codigo_cie10   VARCHAR(10),
  descripcion    VARCHAR(250) NOT NULL,
  observaciones  TEXT,
  registrado_en  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_diag_cons FOREIGN KEY (id_consulta) REFERENCES consulta(id_consulta)
) ENGINE=InnoDB;

-- ---------- Laboratorio (RF-06..RF-10) ----------
CREATE TABLE orden_examen (
  id_orden       INT AUTO_INCREMENT PRIMARY KEY,
  id_turno       INT NOT NULL,
  id_solicitante INT NOT NULL,
  tipo_examen    VARCHAR(100) NOT NULL,
  prioridad      ENUM('NORMAL','URGENTE') NOT NULL DEFAULT 'NORMAL',
  estado         ENUM('GENERADA','ENVIADA','EN_PROCESO','RESULTADO_CARGADO') NOT NULL DEFAULT 'GENERADA',
  generada_en    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  enviada_en     DATETIME NULL,
  CONSTRAINT fk_ord_turno FOREIGN KEY (id_turno) REFERENCES turno(id_turno),
  CONSTRAINT fk_ord_sol   FOREIGN KEY (id_solicitante) REFERENCES usuario(id_usuario)
) ENGINE=InnoDB;

CREATE TABLE muestra (
  id_muestra     INT AUTO_INCREMENT PRIMARY KEY,
  id_orden       INT NOT NULL UNIQUE,
  id_laboratorista INT NOT NULL,
  tipo_muestra   VARCHAR(50) NOT NULL,
  estado         ENUM('TOMADA','PROCESANDO','PROCESADA') NOT NULL DEFAULT 'TOMADA',
  tomada_en      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_mue_orden FOREIGN KEY (id_orden) REFERENCES orden_examen(id_orden),
  CONSTRAINT fk_mue_lab   FOREIGN KEY (id_laboratorista) REFERENCES usuario(id_usuario)
) ENGINE=InnoDB;

CREATE TABLE resultado_lab (
  id_resultado   INT AUTO_INCREMENT PRIMARY KEY,
  id_muestra     INT NOT NULL,
  parametro      VARCHAR(80) NOT NULL,
  valor          VARCHAR(40) NOT NULL,
  unidad         VARCHAR(20),
  rango_referencia VARCHAR(40),
  cargado_en     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_res_mue FOREIGN KEY (id_muestra) REFERENCES muestra(id_muestra)
) ENGINE=InnoDB;

CREATE TABLE notificacion (
  id_notificacion INT AUTO_INCREMENT PRIMARY KEY,
  id_usuario_dest INT NULL,
  id_rol_dest     INT NULL,
  id_turno        INT NULL,
  mensaje         VARCHAR(250) NOT NULL,
  leida           TINYINT(1) NOT NULL DEFAULT 0,
  creada_en       DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_not_usr   FOREIGN KEY (id_usuario_dest) REFERENCES usuario(id_usuario),
  CONSTRAINT fk_not_rol   FOREIGN KEY (id_rol_dest) REFERENCES rol(id_rol),
  CONSTRAINT fk_not_turno FOREIGN KEY (id_turno) REFERENCES turno(id_turno)
) ENGINE=InnoDB;

-- ---------- Farmacia, hospitalización y citas (RF-13..RF-15) ----------
CREATE TABLE receta (
  id_receta      INT AUTO_INCREMENT PRIMARY KEY,
  id_consulta    INT NOT NULL,
  medicamento    VARCHAR(120) NOT NULL,
  dosis          VARCHAR(80) NOT NULL,
  cantidad       INT NOT NULL,
  estado         ENUM('EMITIDA','VALIDADA','DISPENSADA','RECHAZADA') NOT NULL DEFAULT 'EMITIDA',
  id_farmaceutico INT NULL,
  validada_en    DATETIME NULL,
  dispensada_en  DATETIME NULL,
  emitida_en     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_rec_cons FOREIGN KEY (id_consulta) REFERENCES consulta(id_consulta),
  CONSTRAINT fk_rec_farm FOREIGN KEY (id_farmaceutico) REFERENCES usuario(id_usuario),
  CONSTRAINT ck_rec_cant CHECK (cantidad > 0)
) ENGINE=InnoDB;

CREATE TABLE cama (
  id_cama        INT AUTO_INCREMENT PRIMARY KEY,
  codigo         VARCHAR(10) NOT NULL UNIQUE,
  sala           VARCHAR(40) NOT NULL,
  estado         ENUM('DISPONIBLE','OCUPADA','MANTENIMIENTO') NOT NULL DEFAULT 'DISPONIBLE'
) ENGINE=InnoDB;

CREATE TABLE hospitalizacion (
  id_hospitalizacion INT AUTO_INCREMENT PRIMARY KEY,
  id_consulta    INT NOT NULL,
  id_cama        INT NOT NULL,
  id_responsable INT NOT NULL,
  fecha_ingreso  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  fecha_alta     DATETIME NULL,
  tratamiento    TEXT,
  estado         ENUM('ACTIVA','ALTA') NOT NULL DEFAULT 'ACTIVA',
  CONSTRAINT fk_hosp_cons FOREIGN KEY (id_consulta) REFERENCES consulta(id_consulta),
  CONSTRAINT fk_hosp_cama FOREIGN KEY (id_cama) REFERENCES cama(id_cama),
  CONSTRAINT fk_hosp_resp FOREIGN KEY (id_responsable) REFERENCES usuario(id_usuario)
) ENGINE=InnoDB;

CREATE TABLE cita_control (
  id_cita        INT AUTO_INCREMENT PRIMARY KEY,
  id_consulta    INT NOT NULL,
  id_medico      INT NOT NULL,
  fecha_hora     DATETIME NOT NULL,
  motivo         VARCHAR(200),
  estado         ENUM('PROGRAMADA','CUMPLIDA','CANCELADA') NOT NULL DEFAULT 'PROGRAMADA',
  id_agendador   INT NOT NULL,
  UNIQUE KEY uq_cita_medico_hora (id_medico, fecha_hora),   -- evita cruces de agenda (DRU-07)
  CONSTRAINT fk_cita_cons FOREIGN KEY (id_consulta) REFERENCES consulta(id_consulta),
  CONSTRAINT fk_cita_med  FOREIGN KEY (id_medico) REFERENCES usuario(id_usuario),
  CONSTRAINT fk_cita_agen FOREIGN KEY (id_agendador) REFERENCES usuario(id_usuario)
) ENGINE=InnoDB;

-- ---------- Emergencia y morgue (RF-16..RF-18) ----------
CREATE TABLE atencion_emergencia (
  id_emergencia  INT AUTO_INCREMENT PRIMARY KEY,
  id_paciente    INT NOT NULL,
  id_registrador INT NOT NULL,
  condicion      VARCHAR(200) NOT NULL,
  maniobras      VARCHAR(250),
  resultado      ENUM('PENDIENTE','ESTABILIZADO','NO_ESTABILIZADO') NOT NULL DEFAULT 'PENDIENTE',
  llegada_en     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  resultado_en   DATETIME NULL,
  CONSTRAINT fk_emer_pac FOREIGN KEY (id_paciente) REFERENCES paciente(id_paciente),
  CONSTRAINT fk_emer_usr FOREIGN KEY (id_registrador) REFERENCES usuario(id_usuario)
) ENGINE=InnoDB;

CREATE TABLE registro_morgue (
  id_morgue      INT AUTO_INCREMENT PRIMARY KEY,
  id_paciente    INT NOT NULL,
  id_emergencia  INT NULL,
  id_consulta    INT NULL,
  id_responsable INT NOT NULL,
  recibido_en    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  causa_muerte   VARCHAR(200),
  num_certificado VARCHAR(30) UNIQUE,
  certificado_en DATETIME NULL,
  funeraria      VARCHAR(100),
  entregado_en   DATETIME NULL,
  CONSTRAINT fk_mor_pac FOREIGN KEY (id_paciente) REFERENCES paciente(id_paciente),
  CONSTRAINT fk_mor_eme FOREIGN KEY (id_emergencia) REFERENCES atencion_emergencia(id_emergencia),
  CONSTRAINT fk_mor_con FOREIGN KEY (id_consulta) REFERENCES consulta(id_consulta),
  CONSTRAINT fk_mor_usr FOREIGN KEY (id_responsable) REFERENCES usuario(id_usuario)
) ENGINE=InnoDB;

-- ---------- Auditoría (RNF-04 / DRT-06) ----------
CREATE TABLE bitacora (
  id_bitacora    BIGINT AUTO_INCREMENT PRIMARY KEY,
  id_usuario     INT NULL,
  accion         VARCHAR(30) NOT NULL,
  tabla          VARCHAR(40) NOT NULL,
  registro_id    INT NULL,
  detalle        VARCHAR(250),
  ip             VARCHAR(45),
  fecha          DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_bit_usr FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario)
) ENGINE=InnoDB;

-- ---------- Índices de apoyo (RNF-03: respuesta < 3 s) ----------
CREATE INDEX ix_paciente_apellido ON paciente(apellido, nombre);
CREATE INDEX ix_turno_estado ON turno(estado, fecha_turno);
CREATE INDEX ix_orden_estado ON orden_examen(estado);
CREATE INDEX ix_notif_dest ON notificacion(id_rol_dest, leida);
CREATE INDEX ix_bitacora_fecha ON bitacora(fecha);

-- ---------- Vista para reportes ----------
CREATE VIEW v_atencion_paciente AS
SELECT t.id_turno, t.fecha_turno, t.numero_turno, p.cedula,
       CONCAT(p.nombre,' ',p.apellido) AS paciente, t.estado AS estado_turno,
       c.destino, d.descripcion AS diagnostico
FROM turno t
JOIN paciente p ON p.id_paciente = t.id_paciente
LEFT JOIN consulta c ON c.id_turno = t.id_turno
LEFT JOIN diagnostico d ON d.id_consulta = c.id_consulta;
-- ============================================================
-- SIGAH - Script DML de datos iniciales y de prueba
-- Contraseña de todos los usuarios de prueba: Sigah2026*
-- ============================================================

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
SET FOREIGN_KEY_CHECKS=1;
