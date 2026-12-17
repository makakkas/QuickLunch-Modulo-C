-- QuickLunch - Modulo C: Cocina y Produccion
-- Este archivo solo crea la base de datos.
-- Las tablas se crean con: python manage.py migrate
-- Los datos de prueba se cargan con: python manage.py cargar_datos_demo

CREATE DATABASE IF NOT EXISTS cocina_bd
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;
