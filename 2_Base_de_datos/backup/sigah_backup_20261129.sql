/*M!999999\- enable the sandbox mode */ 
-- MariaDB dump 10.19  Distrib 10.11.14-MariaDB, for debian-linux-gnu (x86_64)
--
-- Host: localhost    Database: sigah
-- ------------------------------------------------------
-- Server version	10.11.14-MariaDB-0ubuntu0.24.04.1

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Current Database: `sigah`
--

CREATE DATABASE /*!32312 IF NOT EXISTS*/ `sigah` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci */;

USE `sigah`;

--
-- Table structure for table `atencion_emergencia`
--

DROP TABLE IF EXISTS `atencion_emergencia`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `atencion_emergencia` (
  `id_emergencia` int(11) NOT NULL AUTO_INCREMENT,
  `id_paciente` int(11) NOT NULL,
  `id_registrador` int(11) NOT NULL,
  `condicion` varchar(200) NOT NULL,
  `maniobras` varchar(250) DEFAULT NULL,
  `resultado` enum('PENDIENTE','ESTABILIZADO','NO_ESTABILIZADO') NOT NULL DEFAULT 'PENDIENTE',
  `llegada_en` datetime NOT NULL DEFAULT current_timestamp(),
  `resultado_en` datetime DEFAULT NULL,
  PRIMARY KEY (`id_emergencia`),
  KEY `fk_emer_pac` (`id_paciente`),
  KEY `fk_emer_usr` (`id_registrador`),
  CONSTRAINT `fk_emer_pac` FOREIGN KEY (`id_paciente`) REFERENCES `paciente` (`id_paciente`),
  CONSTRAINT `fk_emer_usr` FOREIGN KEY (`id_registrador`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `atencion_emergencia`
--

LOCK TABLES `atencion_emergencia` WRITE;
/*!40000 ALTER TABLE `atencion_emergencia` DISABLE KEYS */;
/*!40000 ALTER TABLE `atencion_emergencia` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `bitacora`
--

DROP TABLE IF EXISTS `bitacora`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `bitacora` (
  `id_bitacora` bigint(20) NOT NULL AUTO_INCREMENT,
  `id_usuario` int(11) DEFAULT NULL,
  `accion` varchar(30) NOT NULL,
  `tabla` varchar(40) NOT NULL,
  `registro_id` int(11) DEFAULT NULL,
  `detalle` varchar(250) DEFAULT NULL,
  `ip` varchar(45) DEFAULT NULL,
  `fecha` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_bitacora`),
  KEY `fk_bit_usr` (`id_usuario`),
  KEY `ix_bitacora_fecha` (`fecha`),
  CONSTRAINT `fk_bit_usr` FOREIGN KEY (`id_usuario`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `bitacora`
--

LOCK TABLES `bitacora` WRITE;
/*!40000 ALTER TABLE `bitacora` DISABLE KEYS */;
/*!40000 ALTER TABLE `bitacora` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `brazalete`
--

DROP TABLE IF EXISTS `brazalete`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `brazalete` (
  `id_brazalete` int(11) NOT NULL AUTO_INCREMENT,
  `id_turno` int(11) NOT NULL,
  `codigo` varchar(30) NOT NULL,
  `emitido_en` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_brazalete`),
  UNIQUE KEY `id_turno` (`id_turno`),
  UNIQUE KEY `codigo` (`codigo`),
  CONSTRAINT `fk_braz_turno` FOREIGN KEY (`id_turno`) REFERENCES `turno` (`id_turno`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `brazalete`
--

LOCK TABLES `brazalete` WRITE;
/*!40000 ALTER TABLE `brazalete` DISABLE KEYS */;
INSERT INTO `brazalete` VALUES
(1,1,'BRZ-20261129-0001','2026-11-29 22:35:07');
/*!40000 ALTER TABLE `brazalete` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `cama`
--

DROP TABLE IF EXISTS `cama`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `cama` (
  `id_cama` int(11) NOT NULL AUTO_INCREMENT,
  `codigo` varchar(10) NOT NULL,
  `sala` varchar(40) NOT NULL,
  `estado` enum('DISPONIBLE','OCUPADA','MANTENIMIENTO') NOT NULL DEFAULT 'DISPONIBLE',
  PRIMARY KEY (`id_cama`),
  UNIQUE KEY `codigo` (`codigo`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `cama`
--

LOCK TABLES `cama` WRITE;
/*!40000 ALTER TABLE `cama` DISABLE KEYS */;
INSERT INTO `cama` VALUES
(1,'A-01','Medicina Interna','DISPONIBLE'),
(2,'A-02','Medicina Interna','DISPONIBLE'),
(3,'A-03','Medicina Interna','DISPONIBLE'),
(4,'B-01','CirugÃ­a','DISPONIBLE'),
(5,'B-02','CirugÃ­a','DISPONIBLE'),
(6,'C-01','PediatrÃ­a','DISPONIBLE'),
(7,'C-02','PediatrÃ­a','MANTENIMIENTO');
/*!40000 ALTER TABLE `cama` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `cita_control`
--

DROP TABLE IF EXISTS `cita_control`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `cita_control` (
  `id_cita` int(11) NOT NULL AUTO_INCREMENT,
  `id_consulta` int(11) NOT NULL,
  `id_medico` int(11) NOT NULL,
  `fecha_hora` datetime NOT NULL,
  `motivo` varchar(200) DEFAULT NULL,
  `estado` enum('PROGRAMADA','CUMPLIDA','CANCELADA') NOT NULL DEFAULT 'PROGRAMADA',
  `id_agendador` int(11) NOT NULL,
  PRIMARY KEY (`id_cita`),
  UNIQUE KEY `uq_cita_medico_hora` (`id_medico`,`fecha_hora`),
  KEY `fk_cita_cons` (`id_consulta`),
  KEY `fk_cita_agen` (`id_agendador`),
  CONSTRAINT `fk_cita_agen` FOREIGN KEY (`id_agendador`) REFERENCES `usuario` (`id_usuario`),
  CONSTRAINT `fk_cita_cons` FOREIGN KEY (`id_consulta`) REFERENCES `consulta` (`id_consulta`),
  CONSTRAINT `fk_cita_med` FOREIGN KEY (`id_medico`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `cita_control`
--

LOCK TABLES `cita_control` WRITE;
/*!40000 ALTER TABLE `cita_control` DISABLE KEYS */;
/*!40000 ALTER TABLE `cita_control` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `consulta`
--

DROP TABLE IF EXISTS `consulta`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `consulta` (
  `id_consulta` int(11) NOT NULL AUTO_INCREMENT,
  `id_turno` int(11) NOT NULL,
  `id_medico` int(11) NOT NULL,
  `motivo` varchar(250) DEFAULT NULL,
  `destino` enum('ALTA','HOSPITALIZACION','CITA_CONTROL','FALLECIMIENTO') DEFAULT NULL,
  `fecha_consulta` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_consulta`),
  UNIQUE KEY `id_turno` (`id_turno`),
  KEY `fk_cons_med` (`id_medico`),
  CONSTRAINT `fk_cons_med` FOREIGN KEY (`id_medico`) REFERENCES `usuario` (`id_usuario`),
  CONSTRAINT `fk_cons_turno` FOREIGN KEY (`id_turno`) REFERENCES `turno` (`id_turno`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `consulta`
--

LOCK TABLES `consulta` WRITE;
/*!40000 ALTER TABLE `consulta` DISABLE KEYS */;
INSERT INTO `consulta` VALUES
(1,1,4,'Fiebre y malestar general','ALTA','2026-11-29 22:35:07');
/*!40000 ALTER TABLE `consulta` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `diagnostico`
--

DROP TABLE IF EXISTS `diagnostico`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `diagnostico` (
  `id_diagnostico` int(11) NOT NULL AUTO_INCREMENT,
  `id_consulta` int(11) NOT NULL,
  `codigo_cie10` varchar(10) DEFAULT NULL,
  `descripcion` varchar(250) NOT NULL,
  `observaciones` text DEFAULT NULL,
  `registrado_en` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_diagnostico`),
  KEY `fk_diag_cons` (`id_consulta`),
  CONSTRAINT `fk_diag_cons` FOREIGN KEY (`id_consulta`) REFERENCES `consulta` (`id_consulta`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `diagnostico`
--

LOCK TABLES `diagnostico` WRITE;
/*!40000 ALTER TABLE `diagnostico` DISABLE KEYS */;
INSERT INTO `diagnostico` VALUES
(1,1,'J06.9','InfecciÃ³n aguda de vÃ­as respiratorias superiores',NULL,'2026-11-29 22:35:07');
/*!40000 ALTER TABLE `diagnostico` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `expediente_clinico`
--

DROP TABLE IF EXISTS `expediente_clinico`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `expediente_clinico` (
  `id_expediente` int(11) NOT NULL AUTO_INCREMENT,
  `id_paciente` int(11) NOT NULL,
  `num_expediente` varchar(20) NOT NULL,
  `grupo_sanguineo` varchar(5) DEFAULT NULL,
  `alergias` varchar(200) DEFAULT NULL,
  `antecedentes` text DEFAULT NULL,
  `creado_en` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_expediente`),
  UNIQUE KEY `id_paciente` (`id_paciente`),
  UNIQUE KEY `num_expediente` (`num_expediente`),
  CONSTRAINT `fk_exp_paciente` FOREIGN KEY (`id_paciente`) REFERENCES `paciente` (`id_paciente`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `expediente_clinico`
--

LOCK TABLES `expediente_clinico` WRITE;
/*!40000 ALTER TABLE `expediente_clinico` DISABLE KEYS */;
INSERT INTO `expediente_clinico` VALUES
(1,1,'EXP-000001','O+','Penicilina',NULL,'2026-11-29 22:35:07'),
(2,2,'EXP-000002','A+','Ninguna conocida',NULL,'2026-11-29 22:35:07');
/*!40000 ALTER TABLE `expediente_clinico` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `hospitalizacion`
--

DROP TABLE IF EXISTS `hospitalizacion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `hospitalizacion` (
  `id_hospitalizacion` int(11) NOT NULL AUTO_INCREMENT,
  `id_consulta` int(11) NOT NULL,
  `id_cama` int(11) NOT NULL,
  `id_responsable` int(11) NOT NULL,
  `fecha_ingreso` datetime NOT NULL DEFAULT current_timestamp(),
  `fecha_alta` datetime DEFAULT NULL,
  `tratamiento` text DEFAULT NULL,
  `estado` enum('ACTIVA','ALTA') NOT NULL DEFAULT 'ACTIVA',
  PRIMARY KEY (`id_hospitalizacion`),
  KEY `fk_hosp_cons` (`id_consulta`),
  KEY `fk_hosp_cama` (`id_cama`),
  KEY `fk_hosp_resp` (`id_responsable`),
  CONSTRAINT `fk_hosp_cama` FOREIGN KEY (`id_cama`) REFERENCES `cama` (`id_cama`),
  CONSTRAINT `fk_hosp_cons` FOREIGN KEY (`id_consulta`) REFERENCES `consulta` (`id_consulta`),
  CONSTRAINT `fk_hosp_resp` FOREIGN KEY (`id_responsable`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `hospitalizacion`
--

LOCK TABLES `hospitalizacion` WRITE;
/*!40000 ALTER TABLE `hospitalizacion` DISABLE KEYS */;
/*!40000 ALTER TABLE `hospitalizacion` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `muestra`
--

DROP TABLE IF EXISTS `muestra`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `muestra` (
  `id_muestra` int(11) NOT NULL AUTO_INCREMENT,
  `id_orden` int(11) NOT NULL,
  `id_laboratorista` int(11) NOT NULL,
  `tipo_muestra` varchar(50) NOT NULL,
  `estado` enum('TOMADA','PROCESANDO','PROCESADA') NOT NULL DEFAULT 'TOMADA',
  `tomada_en` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_muestra`),
  UNIQUE KEY `id_orden` (`id_orden`),
  KEY `fk_mue_lab` (`id_laboratorista`),
  CONSTRAINT `fk_mue_lab` FOREIGN KEY (`id_laboratorista`) REFERENCES `usuario` (`id_usuario`),
  CONSTRAINT `fk_mue_orden` FOREIGN KEY (`id_orden`) REFERENCES `orden_examen` (`id_orden`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `muestra`
--

LOCK TABLES `muestra` WRITE;
/*!40000 ALTER TABLE `muestra` DISABLE KEYS */;
INSERT INTO `muestra` VALUES
(1,1,5,'Sangre venosa','PROCESADA','2026-11-29 22:35:07');
/*!40000 ALTER TABLE `muestra` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `notificacion`
--

DROP TABLE IF EXISTS `notificacion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `notificacion` (
  `id_notificacion` int(11) NOT NULL AUTO_INCREMENT,
  `id_usuario_dest` int(11) DEFAULT NULL,
  `id_rol_dest` int(11) DEFAULT NULL,
  `id_turno` int(11) DEFAULT NULL,
  `mensaje` varchar(250) NOT NULL,
  `leida` tinyint(1) NOT NULL DEFAULT 0,
  `creada_en` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_notificacion`),
  KEY `fk_not_usr` (`id_usuario_dest`),
  KEY `fk_not_turno` (`id_turno`),
  KEY `ix_notif_dest` (`id_rol_dest`,`leida`),
  CONSTRAINT `fk_not_rol` FOREIGN KEY (`id_rol_dest`) REFERENCES `rol` (`id_rol`),
  CONSTRAINT `fk_not_turno` FOREIGN KEY (`id_turno`) REFERENCES `turno` (`id_turno`),
  CONSTRAINT `fk_not_usr` FOREIGN KEY (`id_usuario_dest`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `notificacion`
--

LOCK TABLES `notificacion` WRITE;
/*!40000 ALTER TABLE `notificacion` DISABLE KEYS */;
INSERT INTO `notificacion` VALUES
(1,NULL,4,1,'Resultados de laboratorio disponibles para el turno 1',0,'2026-11-29 22:35:07');
/*!40000 ALTER TABLE `notificacion` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `orden_examen`
--

DROP TABLE IF EXISTS `orden_examen`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `orden_examen` (
  `id_orden` int(11) NOT NULL AUTO_INCREMENT,
  `id_turno` int(11) NOT NULL,
  `id_solicitante` int(11) NOT NULL,
  `tipo_examen` varchar(100) NOT NULL,
  `prioridad` enum('NORMAL','URGENTE') NOT NULL DEFAULT 'NORMAL',
  `estado` enum('GENERADA','ENVIADA','EN_PROCESO','RESULTADO_CARGADO') NOT NULL DEFAULT 'GENERADA',
  `generada_en` datetime NOT NULL DEFAULT current_timestamp(),
  `enviada_en` datetime DEFAULT NULL,
  PRIMARY KEY (`id_orden`),
  KEY `fk_ord_turno` (`id_turno`),
  KEY `fk_ord_sol` (`id_solicitante`),
  KEY `ix_orden_estado` (`estado`),
  CONSTRAINT `fk_ord_sol` FOREIGN KEY (`id_solicitante`) REFERENCES `usuario` (`id_usuario`),
  CONSTRAINT `fk_ord_turno` FOREIGN KEY (`id_turno`) REFERENCES `turno` (`id_turno`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `orden_examen`
--

LOCK TABLES `orden_examen` WRITE;
/*!40000 ALTER TABLE `orden_examen` DISABLE KEYS */;
INSERT INTO `orden_examen` VALUES
(1,1,3,'Hemograma completo','NORMAL','RESULTADO_CARGADO','2026-11-29 22:35:07','2026-11-29 22:35:07');
/*!40000 ALTER TABLE `orden_examen` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `paciente`
--

DROP TABLE IF EXISTS `paciente`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `paciente` (
  `id_paciente` int(11) NOT NULL AUTO_INCREMENT,
  `cedula` varchar(20) NOT NULL,
  `nombre` varchar(80) NOT NULL,
  `apellido` varchar(80) NOT NULL,
  `fecha_nacimiento` date NOT NULL,
  `sexo` enum('M','F') NOT NULL,
  `telefono` varchar(20) DEFAULT NULL,
  `direccion` varchar(200) DEFAULT NULL,
  `contacto_emergencia` varchar(100) DEFAULT NULL,
  `registrado_por` int(11) DEFAULT NULL,
  `creado_en` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_paciente`),
  UNIQUE KEY `cedula` (`cedula`),
  KEY `fk_paciente_usuario` (`registrado_por`),
  KEY `ix_paciente_apellido` (`apellido`,`nombre`),
  CONSTRAINT `fk_paciente_usuario` FOREIGN KEY (`registrado_por`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `paciente`
--

LOCK TABLES `paciente` WRITE;
/*!40000 ALTER TABLE `paciente` DISABLE KEYS */;
INSERT INTO `paciente` VALUES
(1,'8-123-456','MarÃ­a','GonzÃ¡lez','1985-03-14','F','6000-1111','ChitrÃ©, Herrera','JosÃ© GonzÃ¡lez 6000-2222',2,'2026-11-29 22:35:07'),
(2,'8-765-4321','Juan','PÃ©rez','1972-11-02','M','6000-3333','PanamÃ¡, San Miguelito','Ana PÃ©rez 6000-4444',2,'2026-11-29 22:35:07'),
(3,'4-111-222','LucÃ­a','Mendoza','1999-07-21','F','6000-5555','David, ChiriquÃ­','Rita Mendoza 6000-6666',2,'2026-11-29 22:35:07');
/*!40000 ALTER TABLE `paciente` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `receta`
--

DROP TABLE IF EXISTS `receta`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `receta` (
  `id_receta` int(11) NOT NULL AUTO_INCREMENT,
  `id_consulta` int(11) NOT NULL,
  `medicamento` varchar(120) NOT NULL,
  `dosis` varchar(80) NOT NULL,
  `cantidad` int(11) NOT NULL,
  `estado` enum('EMITIDA','VALIDADA','DISPENSADA','RECHAZADA') NOT NULL DEFAULT 'EMITIDA',
  `id_farmaceutico` int(11) DEFAULT NULL,
  `validada_en` datetime DEFAULT NULL,
  `dispensada_en` datetime DEFAULT NULL,
  `emitida_en` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_receta`),
  KEY `fk_rec_cons` (`id_consulta`),
  KEY `fk_rec_farm` (`id_farmaceutico`),
  CONSTRAINT `fk_rec_cons` FOREIGN KEY (`id_consulta`) REFERENCES `consulta` (`id_consulta`),
  CONSTRAINT `fk_rec_farm` FOREIGN KEY (`id_farmaceutico`) REFERENCES `usuario` (`id_usuario`),
  CONSTRAINT `ck_rec_cant` CHECK (`cantidad` > 0)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `receta`
--

LOCK TABLES `receta` WRITE;
/*!40000 ALTER TABLE `receta` DISABLE KEYS */;
INSERT INTO `receta` VALUES
(1,1,'AcetaminofÃ©n 500 mg','1 tableta cada 8 horas por 5 dÃ­as',15,'EMITIDA',NULL,NULL,NULL,'2026-11-29 22:35:07');
/*!40000 ALTER TABLE `receta` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `registro_morgue`
--

DROP TABLE IF EXISTS `registro_morgue`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `registro_morgue` (
  `id_morgue` int(11) NOT NULL AUTO_INCREMENT,
  `id_paciente` int(11) NOT NULL,
  `id_emergencia` int(11) DEFAULT NULL,
  `id_consulta` int(11) DEFAULT NULL,
  `id_responsable` int(11) NOT NULL,
  `recibido_en` datetime NOT NULL DEFAULT current_timestamp(),
  `causa_muerte` varchar(200) DEFAULT NULL,
  `num_certificado` varchar(30) DEFAULT NULL,
  `certificado_en` datetime DEFAULT NULL,
  `funeraria` varchar(100) DEFAULT NULL,
  `entregado_en` datetime DEFAULT NULL,
  PRIMARY KEY (`id_morgue`),
  UNIQUE KEY `num_certificado` (`num_certificado`),
  KEY `fk_mor_pac` (`id_paciente`),
  KEY `fk_mor_eme` (`id_emergencia`),
  KEY `fk_mor_con` (`id_consulta`),
  KEY `fk_mor_usr` (`id_responsable`),
  CONSTRAINT `fk_mor_con` FOREIGN KEY (`id_consulta`) REFERENCES `consulta` (`id_consulta`),
  CONSTRAINT `fk_mor_eme` FOREIGN KEY (`id_emergencia`) REFERENCES `atencion_emergencia` (`id_emergencia`),
  CONSTRAINT `fk_mor_pac` FOREIGN KEY (`id_paciente`) REFERENCES `paciente` (`id_paciente`),
  CONSTRAINT `fk_mor_usr` FOREIGN KEY (`id_responsable`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `registro_morgue`
--

LOCK TABLES `registro_morgue` WRITE;
/*!40000 ALTER TABLE `registro_morgue` DISABLE KEYS */;
/*!40000 ALTER TABLE `registro_morgue` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `resultado_lab`
--

DROP TABLE IF EXISTS `resultado_lab`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `resultado_lab` (
  `id_resultado` int(11) NOT NULL AUTO_INCREMENT,
  `id_muestra` int(11) NOT NULL,
  `parametro` varchar(80) NOT NULL,
  `valor` varchar(40) NOT NULL,
  `unidad` varchar(20) DEFAULT NULL,
  `rango_referencia` varchar(40) DEFAULT NULL,
  `cargado_en` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_resultado`),
  KEY `fk_res_mue` (`id_muestra`),
  CONSTRAINT `fk_res_mue` FOREIGN KEY (`id_muestra`) REFERENCES `muestra` (`id_muestra`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `resultado_lab`
--

LOCK TABLES `resultado_lab` WRITE;
/*!40000 ALTER TABLE `resultado_lab` DISABLE KEYS */;
INSERT INTO `resultado_lab` VALUES
(1,1,'Hemoglobina','13.2','g/dL','12.0-16.0','2026-11-29 22:35:07'),
(2,1,'Leucocitos','11.5','10^3/uL','4.0-11.0','2026-11-29 22:35:07');
/*!40000 ALTER TABLE `resultado_lab` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `rol`
--

DROP TABLE IF EXISTS `rol`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `rol` (
  `id_rol` int(11) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(40) NOT NULL,
  `descripcion` varchar(120) DEFAULT NULL,
  PRIMARY KEY (`id_rol`),
  UNIQUE KEY `nombre` (`nombre`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `rol`
--

LOCK TABLES `rol` WRITE;
/*!40000 ALTER TABLE `rol` DISABLE KEYS */;
INSERT INTO `rol` VALUES
(1,'ADMIN','Administrador del sistema'),
(2,'RECEPCIONISTA','Registro y admisiÃ³n de pacientes'),
(3,'ENFERMERO','Triaje y signos vitales'),
(4,'MEDICO','Consulta, diagnÃ³stico y destino'),
(5,'LABORATORIO','Procesamiento de muestras y resultados'),
(6,'FARMACEUTICO','ValidaciÃ³n y dispensaciÃ³n de recetas'),
(7,'HOSPITALIZACION','Camas y tratamiento'),
(8,'CITAS','Agenda de citas de control'),
(9,'AMBULANCIA','RecepciÃ³n de emergencias'),
(10,'MORGUE','GestiÃ³n de morgue');
/*!40000 ALTER TABLE `rol` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `signos_vitales`
--

DROP TABLE IF EXISTS `signos_vitales`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `signos_vitales` (
  `id_signos` int(11) NOT NULL AUTO_INCREMENT,
  `id_turno` int(11) NOT NULL,
  `id_enfermero` int(11) NOT NULL,
  `presion_sistolica` smallint(6) NOT NULL,
  `presion_diastolica` smallint(6) NOT NULL,
  `frecuencia_cardiaca` smallint(6) NOT NULL,
  `temperatura` decimal(4,1) NOT NULL,
  `saturacion_o2` smallint(6) DEFAULT NULL,
  `peso_kg` decimal(5,1) DEFAULT NULL,
  `observaciones` varchar(250) DEFAULT NULL,
  `registrado_en` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_signos`),
  KEY `fk_sv_turno` (`id_turno`),
  KEY `fk_sv_enf` (`id_enfermero`),
  CONSTRAINT `fk_sv_enf` FOREIGN KEY (`id_enfermero`) REFERENCES `usuario` (`id_usuario`),
  CONSTRAINT `fk_sv_turno` FOREIGN KEY (`id_turno`) REFERENCES `turno` (`id_turno`),
  CONSTRAINT `ck_sv_temp` CHECK (`temperatura` between 25 and 45)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `signos_vitales`
--

LOCK TABLES `signos_vitales` WRITE;
/*!40000 ALTER TABLE `signos_vitales` DISABLE KEYS */;
INSERT INTO `signos_vitales` VALUES
(1,1,3,130,85,88,37.8,96,68.5,NULL,'2026-11-29 22:35:07');
/*!40000 ALTER TABLE `signos_vitales` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `turno`
--

DROP TABLE IF EXISTS `turno`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `turno` (
  `id_turno` int(11) NOT NULL AUTO_INCREMENT,
  `id_paciente` int(11) NOT NULL,
  `numero_turno` int(11) NOT NULL,
  `prioridad` enum('NORMAL','URGENTE') NOT NULL DEFAULT 'NORMAL',
  `estado` enum('EN_ESPERA','EN_TRIAJE','EN_LABORATORIO','EN_CONSULTA','FINALIZADO') NOT NULL DEFAULT 'EN_ESPERA',
  `fecha_turno` date NOT NULL,
  `hora_emision` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_turno`),
  UNIQUE KEY `uq_turno_dia` (`fecha_turno`,`numero_turno`),
  KEY `fk_turno_paciente` (`id_paciente`),
  KEY `ix_turno_estado` (`estado`,`fecha_turno`),
  CONSTRAINT `fk_turno_paciente` FOREIGN KEY (`id_paciente`) REFERENCES `paciente` (`id_paciente`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `turno`
--

LOCK TABLES `turno` WRITE;
/*!40000 ALTER TABLE `turno` DISABLE KEYS */;
INSERT INTO `turno` VALUES
(1,1,1,'NORMAL','EN_CONSULTA','2026-11-29','2026-11-29 22:35:07');
/*!40000 ALTER TABLE `turno` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `usuario`
--

DROP TABLE IF EXISTS `usuario`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `usuario` (
  `id_usuario` int(11) NOT NULL AUTO_INCREMENT,
  `id_rol` int(11) NOT NULL,
  `nombre` varchar(80) NOT NULL,
  `apellido` varchar(80) NOT NULL,
  `username` varchar(40) NOT NULL,
  `clave_hash` varchar(255) NOT NULL,
  `activo` tinyint(1) NOT NULL DEFAULT 1,
  `creado_en` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_usuario`),
  UNIQUE KEY `username` (`username`),
  KEY `fk_usuario_rol` (`id_rol`),
  CONSTRAINT `fk_usuario_rol` FOREIGN KEY (`id_rol`) REFERENCES `rol` (`id_rol`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `usuario`
--

LOCK TABLES `usuario` WRITE;
/*!40000 ALTER TABLE `usuario` DISABLE KEYS */;
INSERT INTO `usuario` VALUES
(1,1,'Administrador','SIGAH','admin','$2y$10$WYM20HOtJtkhGj/8nf94R.CgMK3ip0wZajujh.aY7YSop4vc49ruC',1,'2026-11-29 22:35:07'),
(2,2,'Rosa','Vergara','recepcion','$2y$10$WYM20HOtJtkhGj/8nf94R.CgMK3ip0wZajujh.aY7YSop4vc49ruC',1,'2026-11-29 22:35:07'),
(3,3,'Marta','Quintero','enfermera','$2y$10$WYM20HOtJtkhGj/8nf94R.CgMK3ip0wZajujh.aY7YSop4vc49ruC',1,'2026-11-29 22:35:07'),
(4,4,'Carlos','Batista','medico','$2y$10$WYM20HOtJtkhGj/8nf94R.CgMK3ip0wZajujh.aY7YSop4vc49ruC',1,'2026-11-29 22:35:07'),
(5,5,'Luis','RodrÃ­guez','laboratorio','$2y$10$WYM20HOtJtkhGj/8nf94R.CgMK3ip0wZajujh.aY7YSop4vc49ruC',1,'2026-11-29 22:35:07'),
(6,6,'Ana','PinzÃ³n','farmacia','$2y$10$WYM20HOtJtkhGj/8nf94R.CgMK3ip0wZajujh.aY7YSop4vc49ruC',1,'2026-11-29 22:35:07'),
(7,7,'Jorge','Salazar','hospital','$2y$10$WYM20HOtJtkhGj/8nf94R.CgMK3ip0wZajujh.aY7YSop4vc49ruC',1,'2026-11-29 22:35:07'),
(8,8,'Elena','Moreno','citas','$2y$10$WYM20HOtJtkhGj/8nf94R.CgMK3ip0wZajujh.aY7YSop4vc49ruC',1,'2026-11-29 22:35:07'),
(9,9,'Pedro','Castillo','ambulancia','$2y$10$WYM20HOtJtkhGj/8nf94R.CgMK3ip0wZajujh.aY7YSop4vc49ruC',1,'2026-11-29 22:35:07'),
(10,10,'SofÃ­a','AraÃºz','morgue','$2y$10$WYM20HOtJtkhGj/8nf94R.CgMK3ip0wZajujh.aY7YSop4vc49ruC',1,'2026-11-29 22:35:07');
/*!40000 ALTER TABLE `usuario` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Temporary table structure for view `v_atencion_paciente`
--

DROP TABLE IF EXISTS `v_atencion_paciente`;
/*!50001 DROP VIEW IF EXISTS `v_atencion_paciente`*/;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8mb4;
/*!50001 CREATE VIEW `v_atencion_paciente` AS SELECT
 1 AS `id_turno`,
  1 AS `fecha_turno`,
  1 AS `numero_turno`,
  1 AS `cedula`,
  1 AS `paciente`,
  1 AS `estado_turno`,
  1 AS `destino`,
  1 AS `diagnostico` */;
SET character_set_client = @saved_cs_client;

--
-- Dumping routines for database 'sigah'
--

--
-- Current Database: `sigah`
--

USE `sigah`;

--
-- Final view structure for view `v_atencion_paciente`
--

/*!50001 DROP VIEW IF EXISTS `v_atencion_paciente`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = latin1 */;
/*!50001 SET character_set_results     = latin1 */;
/*!50001 SET collation_connection      = latin1_swedish_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `v_atencion_paciente` AS select `t`.`id_turno` AS `id_turno`,`t`.`fecha_turno` AS `fecha_turno`,`t`.`numero_turno` AS `numero_turno`,`p`.`cedula` AS `cedula`,concat(`p`.`nombre`,' ',`p`.`apellido`) AS `paciente`,`t`.`estado` AS `estado_turno`,`c`.`destino` AS `destino`,`d`.`descripcion` AS `diagnostico` from (((`turno` `t` join `paciente` `p` on(`p`.`id_paciente` = `t`.`id_paciente`)) left join `consulta` `c` on(`c`.`id_turno` = `t`.`id_turno`)) left join `diagnostico` `d` on(`d`.`id_consulta` = `c`.`id_consulta`)) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-11-29 22:35:07
