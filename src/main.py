from src.extract.jolpica_client import JolpicaClient
from src.transform.results_transformer import ResultsTransformer


def main():
    client = JolpicaClient()
    transformer = ResultsTransformer()

    corridas = client.get_season_results(2024)

    df = transformer.transform(corridas)

    print("\nQuantidade de registros:", len(df))

    print("\nTipos das colunas:")
    print(df.types)

    print("\nValores nulos:")
    print(df.isnull().sum())

    print("\nRegistros duplicados:")
    print(df.duplicated(
        subset=["season", "round", "driver_id"]
    ).sum())

    print("\nQuantidade de etapas:")
    print(df["round"].nunique())

    print(df.head())


if __name__ == "__main__":
    main()