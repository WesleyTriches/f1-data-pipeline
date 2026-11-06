
import requests


class JolpicaClient:
    BASE_URL = "https://api.jolpi.ca/ergast/f1"

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "F1DataPipeline/1.0"
        })

    def get_results(self, season: int, round: int):
        url = f"{self.BASE_URL}/{season}/{round}/results.json"

        response = self.session.get(url, timeout=30)
        response.raise_for_status()

        return response.json()

    def get_season_results(self, season: int):
        url = f"{self.BASE_URL}/{season}/results.json"

        corridas = []
        offset = 0
        limit = 100

        while True:
            response = self.session.get(
                url,
                params={"limit": limit, "offset": offset},
                timeout=30
            )

            response.raise_for_status()
            dados = response.json()

            mrdata = dados["MRData"]
            pagina_corridas = mrdata["RaceTable"]["Races"]

            corridas.extend(pagina_corridas)

            total = int(mrdata["total"])
            offset += int(mrdata["limit"])

            print(f"Buscados até {min(offset, total)} de {total} resultados")

            if offset >= total:
                break

        return corridas
