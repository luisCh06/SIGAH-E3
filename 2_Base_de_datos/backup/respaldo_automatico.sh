#!/bin/bash
# Respaldo diario de SIGAH (RNF-07 / DRT-08). Programar con cron:  0 2 * * * /opt/sigah/db/backup/respaldo_automatico.sh
DEST=/var/backups/sigah; mkdir -p $DEST
mysqldump -u sigah_backup -p"$SIGAH_BACKUP_PASS" --single-transaction --routines --databases sigah | gzip > $DEST/sigah_$(date +%Y%m%d_%H%M).sql.gz
find $DEST -name "sigah_*.sql.gz" -mtime +30 -delete   # retención 30 días
# Restauración:  gunzip -c archivo.sql.gz | mysql -u root -p
