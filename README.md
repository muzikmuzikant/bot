# Kyiv Metro RP Bot

Україномовний Discord-бот для кадрового та службового управління Kyiv Metro RP. RP-зміни проходять у Roblox; на першому етапі присутність і відпрацьовані години підтверджуються вручну.

## Затверджені параметри
- Railway + PostgreSQL
- Python 3.12+, discord.py 2.x
- Відкриті заявки для всіх учасників Discord
- Облік годин без віртуальної зарплати
- Ручне підтвердження Roblox-змін
- Український інтерфейс

## MVP
- `/menu`, `/profile`, `/apply`
- Розгляд заявок кадровиками: прийняти / відхилити
- Створення особової справи після схвалення
- `/shift_create`, `/shift_list`, `/shift_join`, `/shift_attendance`
- Облік годин після ручного підтвердження
- Аудит ключових дій

Інші модулі (екзамени, талони порушень, пояснювальні, відпустки, дошка пошани, переведення, накази, перевірки та статистика) заплановані в ТЗ і ще не входять до цього MVP.

## Локальний запуск
1. Python 3.12+
2. `cp .env.example .env` і заповнити змінні.
3. `pip install -r requirements.txt`
4. `python -m app`

Для локального тестування можна використати SQLite URL з `.env.example`. У Railway додайте PostgreSQL і задайте `DATABASE_URL`.

## Railway
Build: `pip install -r requirements.txt`
Start: `python -m app`

Ніколи не комітьте `.env` або Discord token. Всі секрети задаються через Railway Variables.
