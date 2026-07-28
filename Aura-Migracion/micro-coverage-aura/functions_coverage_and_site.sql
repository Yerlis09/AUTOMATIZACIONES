CREATE OR REPLACE FUNCTION inventario.get_nearest_site_by_tech(
  input_geogs      geography[],
  in_tech          TEXT
)
RETURNS TABLE(
  input_id           DOUBLE PRECISION,
  site_code          TEXT,
  site_name          TEXT,
  site_dist_m        DOUBLE PRECISION,
  mes                TEXT,
  fecha_encendido    TIMESTAMP,
  nombre             TEXT,
  eutrancellfdd      TEXT,
  alta_carga_bajo_th INTEGER
)
LANGUAGE sql STABLE
AS $func$
WITH
  -- 1) Puntos enumerados
  pts AS (
    SELECT
      ord::double precision AS input_id,
      g                     AS geo
    FROM unnest(input_geogs) WITH ORDINALITY AS t(g, ord)
  ),

  -- 2) Unión de todas las fuentes con su tecnología
  combined_sites AS (
    SELECT
      m.mtx_site_id    AS site_code,
      m.sitio          AS site_name,
      NULL::text       AS mes,
      NULL::timestamp  AS fecha_encendido,
      m.nombre         AS nombre,
      m.geom           AS geom,
      'M'              AS src
    FROM inventario.mapper_nacional_update m
    WHERE m.tecnologia = in_tech
      AND m.sector ~ '^[0-9]+$'
      AND (m.sector::integer) < 100
      AND m.sitio NOT LIKE '%\_558'
    UNION ALL
    SELECT DISTINCT
      u.site           AS site_code,
      u.codigo_unired  AS site_name,
      NULL::text       AS mes,
      NULL::timestamp  AS fecha_encendido,
      u.site_name      AS nombre,
      u.geom           AS geom,
      'U'              AS src
    FROM inventario.union_unired_sites u
    UNION ALL
    SELECT
      e.site           AS site_code,
      e.codigo_unired  AS site_name,
      e.mes            AS mes,
      NULL::timestamp  AS fecha_encendido,
      e.site_name      AS nombre,
      e.geom           AS geom,
      'E'              AS src
    FROM inventario.exclusion_unired_sites e
    UNION ALL
    SELECT
      esu.id_tem       AS site_code,
      esu.id_unired    AS site_name,
      NULL::text       AS mes,
      esu.fecha_encendido AS fecha_encendido,
      esu.site_name    AS nombre,
      esu.geom         AS geom,
      'O'              AS src
    FROM inventario.encendido_sitios_unired esu
  ),

  -- 3) Filtrar por tecnología
  sites AS (
    SELECT site_code, site_name, mes, fecha_encendido, nombre, geom
    FROM combined_sites
    WHERE
      (in_tech = 'LTE'    AND src IN ('M','U'))
      OR (in_tech = 'UNIRED' AND src IN ('E','O'))
      OR (in_tech IN ('NR','UMTS') AND src = 'M')
  ),

  -- 4) Calcular distancias y numeración por punto
  all_dists AS (
    SELECT
      p.input_id,
      s.site_code,
      s.site_name,
      ST_Distance(p.geo, s.geom)::double precision AS dist,
      s.mes,
      s.fecha_encendido,
      s.nombre,
      ROW_NUMBER() OVER (
        PARTITION BY p.input_id
        ORDER BY p.geo <-> s.geom
      ) AS rn
    FROM pts p
    JOIN sites s
      ON ST_DWithin(p.geo, s.geom, 5000)
  ),

  -- 5) Seleccionar solo el más cercano por input_id
  nearest AS (
    SELECT
      input_id,
      site_code,
      site_name,
      ROUND(dist::numeric, 2)::double precision AS site_dist_m,
      mes,
      fecha_encendido,
      nombre
    FROM all_dists
    WHERE rn = 1
    ORDER BY input_id
  )

-- 6) Traer datos de lte_bbh_week solo para LTE
SELECT
  n.input_id,
  n.site_code,
  n.site_name,
  n.site_dist_m,
  n.mes,
  n.fecha_encendido,
  n.nombre,
  lw.eutrancellfdd,
  lw.alta_carga__bajo_th
FROM nearest n
LEFT JOIN LATERAL (
  SELECT
    w.eutrancellfdd,
    w.alta_carga__bajo_th
  FROM cab.lte_bbh_week w
  WHERE w.eutrancellfdd LIKE '%' || n.site_name || '%'
    AND w.alta_carga__bajo_th = 1
  LIMIT 1
) AS lw ON true;
$func$;

-- ========================================
-- Función: inventario.get_coverage_level_for_points
-- ========================================
CREATE OR REPLACE FUNCTION inventario.get_coverage_level_for_points(
  input_geogs   geography[], -- array de puntos de entrada
  in_cov_table  text -- nombre de la tabla de cobertura a consultar
)
RETURNS TABLE(
  input_id       INTEGER, -- índice ordinal del punto en el array
  lat_input      DOUBLE PRECISION, -- latitud extraída del punto
  lon_input      DOUBLE PRECISION, -- longitud extraída del punto
  coverage_level DOUBLE precision -- nivel de cobertura (o 0 si no hay)
)
LANGUAGE plpgsql
STABLE
PARALLEL SAFE -- se puede ejecutar en paralelo
AS $func$
DECLARE
  stmt TEXT;
BEGIN
-- Construye el SELECT dinámico, insertando el identificador
-- de la tabla de cobertura (inventario.<in_cov_table>).
  stmt := format($sql$
    SELECT
	  -- ordinality: posición del geo en el array (1,2,3,...)
      t.ordinality::INTEGER AS input_id,
	  -- extrae latitud/longitud de la geometría
      ST_Y(t.geo::geometry)::double precision AS lat_input,
      ST_X(t.geo::geometry)::double precision AS lon_input,
	  -- toma el nivel máximo de cobertura para ese punto; si no hay filas, 0
      COALESCE(MAX(cov.nivel), 0)::double precision AS coverage_level
	-- unnesta el array de geografías y le da un índice
    FROM unnest($1::geography[]) WITH ORDINALITY AS t(geo, ordinality)
    LEFT JOIN inventario.%I cov -- tabla dinámica de cobertura
	  -- primero filtra por bounding-box (índice espacial)
      ON cov.geometry && t.geo::geometry
     AND ST_Contains(cov.geometry, t.geo::geometry) -- luego confirma que el punto está realmente dentro
    GROUP BY t.ordinality, t.geo -- agrupa por cada punto
  $sql$, in_cov_table);

  -- Ejecuta la consulta dinámica, pasando el array de geogs.
  RETURN QUERY EXECUTE stmt USING input_geogs;
END;
$func$;

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_mapper_nacional_update_lte_filters
  ON inventario.mapper_nacional_update (
    tecnologia,
    (sector::integer),
    sitio
  )
  WHERE
    tecnologia IN ('LTE','UMTS','NR')
    AND sector ~ '^[0-9]+$'
    AND (sector::integer) < 100
    AND sitio NOT LIKE '%\_558';

SET max_parallel_workers_per_gather = 4;

CREATE INDEX IF NOT EXISTS mn_bt_tecnologia ON inventario.mapper_nacional_update (tecnologia);

-- Índice parcial para el caso típico (tecnología concreta + filtros de sector)
CREATE INDEX IF NOT EXISTS mn_gist_geom_lte_like
  ON inventario.mapper_nacional_update
  USING GIST (geom)
  WHERE tecnologia IN ('LTE','UMTS','NR')
    AND sector ~ '^[0-9]+$'
    AND (sector::int) < 100
    AND sitio NOT LIKE '%\_558' ESCAPE '\';