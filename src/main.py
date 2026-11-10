
from src.extract.jolpica_client import JolpicaClient
from src.transform.results_transformer import ResultsTransformer
from src.load.postgres_repository import PostgresRepository


def main():
    client = JolpicaClient()
    transformer = ResultsTransformer()
    repository = PostgresRepository()

    # EXTRACT
    corridas = client.get_season_results(2025)

    # TRANSFORM
    df = transformer.transform(corridas)

    print("\nQuantidade de registros:", len(df))

    print("\nTipos das colunas:")
    print(df.dtypes)

    print("\nValores nulos:")
    nulos = df.isnull().sum()
    print(nulos)

    print("\nRegistros duplicados:")
    duplicados = df.duplicated(
        subset=["season", "round", "driver_id"]
    ).sum()
    print(duplicados)

    print("\nQuantidade de etapas:")
    print(df["round"].nunique())

    print("\nPrimeiros registros:")
    print(df.head())

    # VALIDAÇÃO
    if df.empty:
        raise ValueError("Nenhum resultado encontrado")

    if duplicados > 0:
        raise ValueError("Existem resultados duplicados")

    if nulos.sum() > 0:
        raise ValueError("Existem valores nulos nos dados")

    # LOAD
    repository.save_all(df)


if __name__ == "__main__":
    main()
