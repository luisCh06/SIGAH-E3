#!/bin/bash
# Restaura la BD a su estado inicial (DDL + datos iniciales + usuario de aplicación)
D="$(dirname "$0")/../db"; mysql -uroot < $D/01_sigah_ddl.sql && mysql -uroot < $D/02_sigah_dml_datos.sql && mysql -uroot < $D/03_usuario_bd.sql
