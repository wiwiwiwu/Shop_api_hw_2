# REST API интернет-магазина

## Требования

Python 3.12, 3.13 или 3.14.

## Локальный запуск

Клонируйте репозиторий или распакуйте архив с исходным кодом. 
Выполняйте команды из папки с файлами `main.py` и `requirements.txt`.

### Windows

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

### Linux и macOS

```bash
python -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python -m uvicorn main:app --reload
```
 

Если нужная версия Python у вас запускается другой командой, подставьте её в первую строку. Например, если на Windows вы запускаете Python через `python3.14.exe`, выполните `python3.14.exe -m venv .venv`. Затем установите зависимости и запустите сервер командами из того же блока.

После запуска откройте [Swagger UI](http://127.0.0.1:8000/docs). Приложение автоматически создаёт файл базы SQLite `shop.db` и таблицы. 
