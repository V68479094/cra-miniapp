# Решение проблемы с виртуальным окружением

## Проблема: "Имя не распознано как имя командлета"

Эта ошибка означает, что виртуальное окружение либо не создано, либо находится в другом месте.

## Решение 1: Проверьте, есть ли виртуальное окружение

В PowerShell выполните:
```powershell
dir venv
```

**Если папки `venv` нет:**
- Виртуальное окружение не создано
- Перейдите к Решению 2

**Если папка `venv` есть:**
- Проверьте содержимое:
  ```powershell
  dir venv\Scripts
  ```
- Если там есть файлы, но активация не работает, перейдите к Решению 3

## Решение 2: Создайте виртуальное окружение

1. Убедитесь, что Python установлен:
   ```powershell
   python --version
   ```

2. Создайте виртуальное окружение:
   ```powershell
   python -m venv venv
   ```

3. Подождите несколько секунд, пока создастся окружение

4. Активируйте его:
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

5. Если появилась ошибка о политике выполнения:
   ```powershell
   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
   ```
   Затем снова:
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

6. Установите зависимости:
   ```powershell
   pip install -r requirements.txt
   ```

## Решение 3: Используйте альтернативные способы активации

### Вариант A: Через activate.bat (работает в CMD и PowerShell)

```powershell
venv\Scripts\activate.bat
```

### Вариант B: Используйте CMD вместо PowerShell

1. Откройте CMD (Win + R → введите `cmd`)
2. Перейдите в папку:
   ```cmd
   cd E:\bot\vonka\tioma
   ```
3. Активируйте:
   ```cmd
   venv\Scripts\activate.bat
   ```

### Вариант C: Работайте без виртуального окружения

Если у вас Python установлен глобально и все библиотеки уже установлены:

1. Пропустите активацию виртуального окружения
2. Просто запускайте команды напрямую:
   ```powershell
   python main.py
   python webhook_server.py
   ```

**Проверка:** Если команды работают без активации, значит все библиотеки установлены глобально.

## Решение 4: Проверьте путь к Python

Если Python не найден:

1. Проверьте установку:
   ```powershell
   python --version
   ```

2. Если не работает, попробуйте:
   ```powershell
   py --version
   ```

3. Если `py` работает, используйте его вместо `python`:
   ```powershell
   py -m venv venv
   py main.py
   ```

## Быстрая проверка

Выполните эти команды по порядку:

```powershell
# 1. Проверка Python
python --version

# 2. Проверка наличия venv
dir venv

# 3. Если venv нет - создайте
python -m venv venv

# 4. Активируйте (попробуйте оба варианта)
.\venv\Scripts\Activate.ps1
# или
venv\Scripts\activate.bat

# 5. Установите зависимости
pip install -r requirements.txt
```

## Если ничего не помогает

1. Убедитесь, что вы находитесь в правильной папке:
   ```powershell
   pwd
   ```
   Должно быть: `E:\bot\vonka\tioma`

2. Проверьте, что файлы есть:
   ```powershell
   dir main.py
   dir webhook_server.py
   ```

3. Попробуйте запустить без виртуального окружения:
   ```powershell
   python main.py
   ```
   
   Если работает - значит все библиотеки установлены глобально, виртуальное окружение не нужно.

