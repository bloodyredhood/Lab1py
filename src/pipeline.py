import argparse
import pandas as pd
import os
import logging

# Настраиваем логирование в файл (как требует методичка)
logging.basicConfig(
    filename="pipeline.log", level=logging.INFO, format="%(asctime)s - %(message)s"
)


def load_data(path):
    try:
        df = pd.read_csv(path)
        logging.info(f"Данные загружены: {len(df)} строк")
        return df
    except Exception as e:
        logging.error(f"Ошибка при чтении файла: {e}")
        print(f"Ошибка: {e}")
        return None


def clean_data(df):
    if df is None:
        return None
    # Простая очистка для примера (можно расширить)
    df.columns = [c.lower().replace(" ", "_") for c in df.columns]
    df = df.drop_duplicates()
    return df


def save_data(df, path):
    if df is None:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_parquet(path, index=False)
    logging.info(f"Данные сохранены в {path}: {len(df)} строк")
    print(f"Сохранено: {path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Конвейер обработки данных")
    parser.add_argument(
        "--input", type=str, required=True, help="Путь к исходному файлу"
    )
    parser.add_argument(
        "--output", type=str, required=True, help="Путь к файлу результата"
    )
    parser.add_argument(
        "--mode",
        type=str,
        choices=["full", "sample"],
        default="full",
        help="Режим работы (full или sample)",
    )

    args = parser.parse_args()

    print(f"Запуск в режиме: {args.mode}")
    df = load_data(args.input)

    # Если выбран режим sample, берем только первые 200 строк (для отладки)
    if args.mode == "sample" and df is not None:
        df = df.head(200)
        print("Взят отладочный срез (200 строк)")

    df_clean = clean_data(df)
    save_data(df_clean, args.output)
