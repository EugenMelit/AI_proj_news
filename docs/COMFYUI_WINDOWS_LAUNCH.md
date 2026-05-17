# ComfyUI Windows Launch Checklist

## 1. Что должно быть уже готово
- frontend работает на `http://localhost:3000`;
- backend работает на `http://127.0.0.1:8000`;
- flux gateway работает на `http://127.0.0.1:8001`;
- в проекте уже настроены [backend/.env.example](backend/.env.example), [flux_gateway/.env.example](flux_gateway/.env.example) и workflow [flux_gateway/workflows/flux_edit_workflow.json](flux_gateway/workflows/flux_edit_workflow.json).

## 2. Что нужно установить вне репозитория
### Обязательно
- Python `3.10` или `3.11`;
- Git;
- NVIDIA driver + CUDA-совместимая видеокарта, если хотите нормальную скорость генерации.

### Рекомендуемо
- `ComfyUI` через git clone, а не portable build, чтобы было проще управлять зависимостями.

## 3. Рекомендуемая папка установки
Пример:
- `C:/AI/ComfyUI`

## 4. Команды установки ComfyUI на Windows
Откройте PowerShell и выполните:

```powershell
New-Item -ItemType Directory -Force -Path "C:\AI" | Out-Null
Set-Location "C:\AI"
git clone https://github.com/comfyanonymous/ComfyUI.git
Set-Location "C:\AI\ComfyUI"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 5. Куда положить модель FLUX.1 Schnell
Положите checkpoint файл сюда:
- `C:/AI/ComfyUI/models/checkpoints/flux1-schnell-fp8.safetensors`

Имя файла должно совпасть со значением `COMFYUI_CHECKPOINT_NAME` в [flux_gateway/.env.example](flux_gateway/.env.example).

Если имя у вас другое, потом поменяйте его в `.env` для gateway.

## 6. Точная команда запуска ComfyUI под Windows
После установки запускайте так:

```powershell
Set-Location "C:\AI\ComfyUI"
.\.venv\Scripts\Activate.ps1
python main.py --listen 127.0.0.1 --port 8188
```

Это и есть рекомендованная точная команда запуска для вашего текущего проекта.

## 7. Как проверить, что ComfyUI поднялся
После запуска должны открываться:
- `http://127.0.0.1:8188`
- `http://127.0.0.1:8188/history`

Если UI открылся в браузере — базовый запуск успешен.

## 8. Как связать ComfyUI с вашим проектом
### Шаг 1
Скопируйте [flux_gateway/.env.example](flux_gateway/.env.example) в `flux_gateway/.env`.

### Шаг 2
Убедитесь, что там стоят такие значения:

```env
COMFYUI_BASE_URL=http://127.0.0.1:8188
COMFYUI_CHECKPOINT_NAME=flux1-schnell-fp8.safetensors
OUTPUT_NODE_ID=8
WORKFLOW_TEMPLATE_PATH=workflows/flux_edit_workflow.json
```

### Шаг 3
Если файл модели называется иначе, измените только:
- `COMFYUI_CHECKPOINT_NAME`

## 9. Порядок запуска всей цепочки
Запускайте в таком порядке:

### Терминал 1 — ComfyUI
```powershell
Set-Location "C:\AI\ComfyUI"
.\.venv\Scripts\Activate.ps1
python main.py --listen 127.0.0.1 --port 8188
```

### Терминал 2 — FLUX gateway
```powershell
Set-Location "C:\Users\Yevhen.Surhan\Desktop\AI_proj\flux_gateway"
& "C:\Users\Yevhen.Surhan\Desktop\AI_proj\.venv\Scripts\python.exe" -m uvicorn app.main:app --host 0.0.0.0 --port 8001
```

### Терминал 3 — backend
```powershell
Set-Location "C:\Users\Yevhen.Surhan\Desktop\AI_proj\backend"
& "C:\Users\Yevhen.Surhan\Desktop\AI_proj\.venv\Scripts\python.exe" -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Терминал 4 — frontend
```powershell
Set-Location "C:\Users\Yevhen.Surhan\Desktop\AI_proj\frontend"
npm run dev
```

## 10. Быстрая проверка перед первым запросом
Проверьте по очереди:
- `http://127.0.0.1:8188` — ComfyUI UI жив;
- `http://127.0.0.1:8001/health` — gateway жив;
- `http://127.0.0.1:8000/api/v1/health` — backend жив;
- `http://localhost:3000` — frontend жив.

## 11. Если генерация не пошла
### Ошибка 1: `ComfyUI request failed`
Причина:
- ComfyUI не запущен;
- неверный `COMFYUI_BASE_URL`;
- workflow несовместим с вашей версией ComfyUI.

### Ошибка 2: `Workflow template not found`
Причина:
- отсутствует [flux_gateway/workflows/flux_edit_workflow.json](flux_gateway/workflows/flux_edit_workflow.json).

### Ошибка 3: `ComfyUI did not return prompt_id`
Причина:
- ComfyUI не принял workflow;
- не найден нужный checkpoint;
- один из `class_type` не поддерживается в вашей сборке.

### Ошибка 4: `ComfyUI output does not contain images`
Причина:
- `OUTPUT_NODE_ID` не совпадает с финальным `SaveImage` node.

## 12. Самая важная практическая рекомендация
Для первого успешного запуска ничего не усложняйте:
- используйте `FLUX.1 Schnell`;
- оставьте текущий workflow как есть;
- добейтесь сначала одного успешного ответа через `POST /generate`;
- только потом переходите к более сложному workflow или `FLUX.1 Dev`.
