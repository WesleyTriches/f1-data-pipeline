import pandas as pd

class ResultsTransformer:

    def transform(self, corridas: list) -> pd.DataFrame:
        registros = []

        for corrida in corridas:
            for resultado in corrida["Results"]:
                registros.append({
                    "season": int(corrida["season"]),
                    "round": int(corrida["round"]),
                    "driver_id": resultado["Driver"]["driverId"],
                    "driver_name": (
                        resultado["Driver"]["givenName"] + " " +
                        resultado["Driver"]["familyName"]
                    ),
                    "constructor_id": resultado["Constructor"]["constructorId"],
                    "constructor_name": resultado["Constructor"]["name"],
                    "grid": int(resultado["grid"]),
                    "position": int(resultado["position"]),
                    "points": float(resultado["points"])
                })

        return pd.DataFrame(registros)