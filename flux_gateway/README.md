# FLUX Gateway

Минимальный локальный сервис на Python, который принимает `image + prompt`, проксирует их в `ComfyUI` и возвращает готовое изображение в формате base64 JSON.

Текущий шаблон в [flux_gateway/workflows/flux_edit_workflow.json](flux_gateway/workflows/flux_edit_workflow.json) — это стартовый `img2img` workflow для `FLUX.1 Schnell` через checkpoint-режим в `ComfyUI`.

## Что делает сервис
- принимает `POST /generate` с `multipart/form-data`;
- загружает изображение в `ComfyUI` через `/upload/image`;
- загружает workflow template из `workflows/flux_edit_workflow.json`;
- подставляет `prompt` и имя загруженного изображения;
- отправляет workflow в `ComfyUI` через `/prompt`;
- опрашивает `/history/{prompt_id}`;
- скачивает результат через `/view`;
- возвращает JSON с `image_base64`.

## Запуск
1. Скопируйте `.env.example` в `.env`.
2. Убедитесь, что checkpoint `FLUX.1 Schnell` лежит в папке `ComfyUI/models/checkpoints`.
3. Проверьте или скорректируйте имя файла в `COMFYUI_CHECKPOINT_NAME`.
4. При необходимости замените стартовый workflow на экспортированный из `ComfyUI` API JSON.
5. Если заменяете workflow, сохраните placeholders:
   - `{{PROMPT}}`
   - `{{NEGATIVE_PROMPT}}`
   - `{{INPUT_IMAGE}}`
  - `{{CHECKPOINT_NAME}}`
  - `{{STEPS}}`
  - `{{CFG}}`
  - `{{DENOISE}}`
  - `{{SAMPLER_NAME}}`
  - `{{SCHEDULER}}`
  - `{{SEED}}`
  - `{{FILENAME_PREFIX}}`
6. Укажите `OUTPUT_NODE_ID` как id финального output node.
7. Установите зависимости и запустите сервис.

## Команда запуска
```powershell
cd flux_gateway
..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8001
```

## Healthcheck
- `GET /health`

## Основной endpoint
- `POST /generate`
  - поле `image`: файл
  - поле `prompt`: строка

## Важное замечание
- Текущий workflow — это практичный стартовый шаблон для `FLUX.1 Schnell img2img`, но не универсальная production-схема.
- Для более точного редактирования фото лучше позже перейти на экспортированный workflow под `FLUX.1 Kontext` / `Fill` или ваш собственный `ComfyUI` graph.
