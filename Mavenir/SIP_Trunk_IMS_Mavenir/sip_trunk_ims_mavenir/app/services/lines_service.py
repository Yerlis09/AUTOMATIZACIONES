from typing import Any, Dict, List
from app.core.mavenir_client import MavenirClient
from app.schemas.lines import LinesRequest, LineCreate, LineUsageType, LineCreated


class PbxLinesService:
    """
    Lógica para convertir LineCreate -> JSON de Mavenir y llamar a /wsg/v1/lines.
    """

    def __init__(self, client: MavenirClient | None = None) -> None:
        self.client = client or MavenirClient()

    def _build_payload(self, line: LineCreate) -> Dict:
        """
        Construye el JSON EXACTO que espera Mavenir según el usage_type:

        pilot/main/distinct:
        {
          "Line": {
            "number": "...",
            "type": "pbx",
            "usageType": "...",
            "status": "Active",
            "entityId": "...",
            "infix": "true/false" (solo si aplica)
          }
        }

        wildcard:
        {
          "Line": {
            "numberStart": "...",
            "numberEnd": "...",
            "type": "pbx",
            "usageType": "wildcard",
            "status": "Active",
            "entityId": "...",
            "infix": "false/true"
          }
        }
        """
        base: Dict = {
            "Line": {
                "type": "pbx",
                "usageType": line.usage_type.value,
                "status": "Active",
                "entityId": line.entity_id,
            }
        }

        if line.usage_type == LineUsageType.WILDCARD:
            base["Line"]["numberStart"] = line.number_start
            base["Line"]["numberEnd"] = line.number_end
            base["Line"]["infix"] = "true" if line.infix else "false"
        else:
            base["Line"]["number"] = line.number
            if line.infix is not None:
                base["Line"]["infix"] = "true" if line.infix else "false"

        return base

    async def create_lines(self, req: LinesRequest) -> List[LineCreated]:
        """
        Crea todas las líneas indicadas en `req`.

        - Llama a Mavenir por cada línea (pilot/main/distinct/wildcard).
        - SOLO agrega al resultado las que respondan con HTTP 2xx
          y `error == False` en el dict de `_parse_response`.
        - Las que den 4xx/5xx quedan solo en el log (no se cuentan ni retornan).
        """
        created: List[LineCreated] = []

        for line in req.lines:
            payload = self._build_payload(line)
            result = await self.client.create_line(payload)

            status = result.get("status_code", 0)
            error = result.get("error", False)

            # ❌ Si no fue 2xx o viene marcado como error → NO se cuenta
            if not (200 <= status < 300) or error:
                continue

            # Armar representación “number” para la respuesta
            if line.usage_type == LineUsageType.WILDCARD:
                number_repr = f"{line.number_start}-{line.number_end}"
            else:
                number_repr = line.number

            created.append(
                LineCreated(
                    usage_type=line.usage_type,
                    number=number_repr,
                    raw_response=result,
                )
            )

        return created


    async def delete_line(self, number: str) -> Dict[str, Any]:
        """
        Elimina una línea en Mavenir.

        El identificador es el 'number' que se usó al crearla.
        """
        return await self.client.delete_line(number)
    

    async def get_line(self, number: str) -> Dict[str, Any]:
        """
        Consulta una línea específica en Mavenir.

        - pilot / main / distinct  -> number (ej: '5720006084366100')
        - wildcard (full range)    -> numberStart (ej: '576084366100')
        """
        return await self.client.get_line(number)

    async def get_lines_for_pbx(self, pbx_entity_id: str) -> Dict[str, Any]:
        """
        Consulta todas las líneas asociadas a un PBX dinámico.

        pbx_entity_id = entityId del PBX
        ej: '576084366100-tg-0@siptrunk.movistar.co'
        """
        return await self.client.get_lines_by_pbx(pbx_entity_id)
    
    async def create_lines_results(self, req: LinesRequest) -> List[Dict[str, Any]]:
        """
        Crea líneas y retorna el RESULTADO de cada una (2xx o error),
        para que Bulk pueda mostrar registered y not_registered.
        """
        results: List[Dict[str, Any]] = []

        for line in req.lines:
            payload = self._build_payload(line)
            result = await self.client.create_line(payload)

            # armamos identifier estándar para bulk
            if line.usage_type == LineUsageType.WILDCARD:
                identifier = f"{line.number_start}-{line.number_end}"
            else:
                identifier = line.number

            results.append(
                {
                    "line": line,
                    "identifier": identifier,
                    "status_code": int(result.get("status_code", 0) or 0),
                    "body": result.get("body"),
                    "already_exists": bool(result.get("already_exists", False)),
                    "conflict": bool(result.get("conflict", False)),
                }
            )

        return results
