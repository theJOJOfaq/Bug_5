from loguru import logger
import csv
import os
import datetime

logger.remove()

DATE_FORMATS = ('%Y-%m-%d %H:%M:%S.%f', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d')


class FinanceTracker:
    def __init__(self, transactions_file="transactions.csv"):
        self.transactions_file = transactions_file
        self.balance = 0.0
        self.load_transactions()

    def load_transactions(self):
        logger.info("Загрузка транзакций из файла...")
        self.balance = 0.0
        if not os.path.exists(self.transactions_file):
            logger.info("Файл транзакций не найден. Текущий баланс: 0")
            return

        with open(self.transactions_file, mode='r', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file, delimiter=';')
            for row in reader:
                try:
                    amount = float(row['Сумма'])
                except (TypeError, ValueError):
                    logger.error(
                        f"Ошибка при чтении транзакции: не удается преобразовать сумму в число. Запись: {row}")
                    continue

                if row.get('Тип') == 'Доход':
                    self.balance += amount
                elif row.get('Тип') == 'Расход':
                    self.balance -= amount
        logger.info(f"Баланс загружен. Текущий баланс: {self.balance}")

    def log_transaction(self, transaction_type, amount, description):
        logger.info(f"Запись новой транзакции: Тип - {transaction_type}, Сумма - {amount}, Описание - {description}")
        timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')
        file_exists = os.path.exists(self.transactions_file) and os.path.getsize(self.transactions_file) > 0

        with open(self.transactions_file, mode='a', newline='', encoding='utf-8') as file:
            fieldnames = ['Дата', 'Тип', 'Сумма', 'Описание']
            writer = csv.DictWriter(file, fieldnames=fieldnames, delimiter=';')

            if not file_exists:
                writer.writeheader()

            writer.writerow({
                'Дата': timestamp,
                'Тип': transaction_type,
                'Сумма': amount,
                'Описание': description
            })

        if transaction_type == 'Доход':
            self.balance += amount
        elif transaction_type == 'Расход':
            self.balance -= amount

        logger.info(f'Транзакция записана. Текущий баланс: {self.balance}')

    @staticmethod
    def _parse_date(value):
        for date_format in DATE_FORMATS:
            try:
                return datetime.datetime.strptime(value, date_format)
            except (TypeError, ValueError):
                continue
        return None

    def get_monthly_transactions(self):
        now = datetime.datetime.now()
        current_month = now.month
        current_year = now.year
        logger.info(f"Поиск транзакций за текущий месяц (месяц {current_month})...")
        monthly_transactions = []

        if not os.path.exists(self.transactions_file):
            logger.info("Файл транзакций не найден. Поиск завершен.")
            return monthly_transactions

        with open(self.transactions_file, mode='r', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file, delimiter=';')
            for row in reader:
                transaction_date = self._parse_date(row.get('Дата'))
                if transaction_date is None:
                    logger.error(f"Ошибка при чтении транзакции: неверный формат даты. Запись: {row}")
                    continue
                if transaction_date.month == current_month and transaction_date.year == current_year:
                    monthly_transactions.append(row)
        logger.info("Поиск завершен.")
        return monthly_transactions


def main():
    logger.add("finance_tracker.log", rotation="10 MB")  # Запись в файл finance_tracker.log

    logger.info("Запуск приложения...")
    tracker = FinanceTracker()

    while True:
        print(f"Ваш баланс: {tracker.balance} Выберите действие:")
        print("1. Записать доход")
        print("2. Записать расход")
        print("3. Просмотреть транзакции за текущий месяц")
        print("4. Выйти")
        choice = input("Ваш выбор: ")

        if choice == '1':
            try:
                amount = float(input("Введите сумму дохода: "))
            except ValueError:
                logger.error("Ошибка: введенная сумма дохода не является числом.")
                continue
            description = input("Введите описание: ")
            tracker.log_transaction('Доход', amount, description)

        elif choice == '2':
            try:
                amount = float(input("Введите сумму расхода: "))
            except ValueError:
                logger.error("Ошибка: введенная сумма расхода не является числом.")
                continue
            description = input("Введите описание: ")
            tracker.log_transaction('Расход', amount, description)

        elif choice == '3':
            monthly_transactions = tracker.get_monthly_transactions()
            if not monthly_transactions:
                print("Нет транзакций за текущий месяц.")
            else:
                print("Транзакции за текущий месяц:")
                for transaction in monthly_transactions:
                    print(
                        f"{transaction['Дата']} - {transaction['Тип']} - "
                        f"{transaction['Сумма']} - {transaction['Описание']}")

        elif choice == '4':
            logger.info("Завершение приложения.")
            break
        else:
            print("Неверный выбор. Пожалуйста, выберите действие снова.")
            logger.warning("Пользователь ввёл неожидаемый вариант")


if __name__ == "__main__":
    main()
