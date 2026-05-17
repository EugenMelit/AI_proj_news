"use client";

import { ChangeEvent, useEffect, useState } from "react";

type GenerationResponse = {
  generation_id: string;
  status: string;
  prompt: string;
  source_filename: string;
  provider: string;
  result_image_url?: string | null;
  result_image_data_url?: string | null;
  detail?: string | null;
};

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

export default function Home() {
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [fileName, setFileName] = useState<string>("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [posePreviewUrl, setPosePreviewUrl] = useState<string | null>(null);
  const [poseFileName, setPoseFileName] = useState<string>("");
  const [poseFile, setPoseFile] = useState<File | null>(null);
  const [prompt, setPrompt] = useState<string>("");
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);
  const [errorMessage, setErrorMessage] = useState<string>("");
  const [generationResult, setGenerationResult] = useState<GenerationResponse | null>(null);

  useEffect(() => {
    return () => {
      if (previewUrl) {
        URL.revokeObjectURL(previewUrl);
      }
      if (posePreviewUrl) {
        URL.revokeObjectURL(posePreviewUrl);
      }
    };
  }, [posePreviewUrl, previewUrl]);

  const handleFileChange = (event: ChangeEvent<HTMLInputElement>) => {
    const selectedFile = event.target.files?.[0];

    if (!selectedFile) {
      if (previewUrl) {
        URL.revokeObjectURL(previewUrl);
      }
      setPreviewUrl(null);
      setFileName("");
      setSelectedFile(null);
      return;
    }

    if (previewUrl) {
      URL.revokeObjectURL(previewUrl);
    }

    const nextPreviewUrl = URL.createObjectURL(selectedFile);
    setPreviewUrl(nextPreviewUrl);
    setFileName(selectedFile.name);
    setSelectedFile(selectedFile);
    setGenerationResult(null);
    setErrorMessage("");
  };

  const handlePoseFileChange = (event: ChangeEvent<HTMLInputElement>) => {
    const selectedPoseFile = event.target.files?.[0];

    if (!selectedPoseFile) {
      if (posePreviewUrl) {
        URL.revokeObjectURL(posePreviewUrl);
      }
      setPosePreviewUrl(null);
      setPoseFileName("");
      setPoseFile(null);
      return;
    }

    if (posePreviewUrl) {
      URL.revokeObjectURL(posePreviewUrl);
    }

    const nextPosePreviewUrl = URL.createObjectURL(selectedPoseFile);
    setPosePreviewUrl(nextPosePreviewUrl);
    setPoseFileName(selectedPoseFile.name);
    setPoseFile(selectedPoseFile);
    setGenerationResult(null);
    setErrorMessage("");
  };

  const handleSubmit = async () => {
    if (!selectedFile) {
      setErrorMessage("Сначала выберите изображение.");
      return;
    }

    if (!prompt.trim()) {
      setErrorMessage("Введите промпт для AI.");
      return;
    }

    const formData = new FormData();
    formData.append("image", selectedFile);
    formData.append("prompt", prompt.trim());
    if (poseFile) {
      formData.append("pose_image", poseFile);
    }

    setIsSubmitting(true);
    setErrorMessage("");

    try {
      const response = await fetch(`${API_BASE_URL}/generations`, {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        const errorBody = (await response.json().catch(() => null)) as { detail?: string } | null;
        throw new Error(errorBody?.detail || "Не удалось сгенерировать изображение.");
      }

      const result = (await response.json()) as GenerationResponse;
      setGenerationResult(result);
    } catch (error) {
      const nextErrorMessage = error instanceof Error ? error.message : "Неизвестная ошибка запроса.";
      setErrorMessage(nextErrorMessage);
      setGenerationResult(null);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <main className="page-shell">
      <section className="editor-card">
        <div className="hero-copy">
          <span className="eyebrow">AI Photo Editor</span>
          <h1>Загрузите свое фото и опишите, как AI должен его изменить</h1>
          <p>
            Это стартовый экран MVP: сначала пользователь добавляет изображение, затем пишет
            промпт и запускает генерацию.
          </p>
        </div>

        <label className={`upload-zone${previewUrl ? " has-preview" : ""}`} htmlFor="photo-upload">
          <input id="photo-upload" type="file" accept="image/*" onChange={handleFileChange} />

          {previewUrl ? (
            <>
              <img className="preview-image" src={previewUrl} alt="Предпросмотр загруженного изображения" />
              <div className="preview-overlay">
                <strong>{fileName}</strong>
                <span>Нажмите, чтобы выбрать другое фото</span>
              </div>
            </>
          ) : (
            <>
              <div className="upload-icon" aria-hidden="true">
                +
              </div>
              <div className="upload-text">
                <strong>Загрузите свое фото</strong>
                <span>Нажмите сюда или перетащите изображение в область загрузки</span>
              </div>
            </>
          )}
        </label>

        <div className="pose-card">
          <div className="pose-copy">
            <strong>Референс позы для OpenPose / ControlNet</strong>
            <span>
              Необязательно. Лучше всего работает с картинкой-скелетом OpenPose или фото-референсом с очень читаемой позой.
            </span>
          </div>

          <label className={`upload-zone compact${posePreviewUrl ? " has-preview" : ""}`} htmlFor="pose-upload">
            <input id="pose-upload" type="file" accept="image/*" onChange={handlePoseFileChange} />

            {posePreviewUrl ? (
              <>
                <img className="preview-image" src={posePreviewUrl} alt="Предпросмотр референса позы" />
                <div className="preview-overlay">
                  <strong>{poseFileName}</strong>
                  <span>Нажмите, чтобы заменить референс позы</span>
                </div>
              </>
            ) : (
              <div className="upload-text">
                <strong>Добавьте pose reference</strong>
                <span>Если поле пустое, генерация пойдет по старому img2img-сценарию</span>
              </div>
            )}
          </label>
        </div>

        <div className="prompt-block">
          <label className="prompt-label" htmlFor="prompt">
            Промпт для AI
          </label>
          <textarea
            id="prompt"
            className="prompt-input"
            placeholder="Например: red leather jacket, dynamic side pose, one arm raised, fashion editorial, clean studio lighting"
            rows={6}
            value={prompt}
            onChange={(event) => setPrompt(event.target.value)}
          />
          <p className="prompt-hint">
            Для позы пишите конкретно: угол корпуса, положение рук, направление взгляда, полный или полуоборот, тип кадра.
          </p>
        </div>

        <div className="actions-row">
          <button className="generate-button" type="button" onClick={handleSubmit} disabled={isSubmitting}>
            {isSubmitting ? "Генерация..." : "Сгенерировать фото"}
          </button>
          <span className="api-caption">Backend API: {API_BASE_URL}</span>
        </div>

        {errorMessage ? <div className="feedback-message error">{errorMessage}</div> : null}

        {generationResult?.result_image_data_url ? (
          <section className="result-card">
            <div className="result-copy">
              <span className="result-badge">Результат</span>
              <h2>Сгенерированное изображение</h2>
              <p>
                Провайдер: <strong>{generationResult.provider}</strong>
              </p>
              {generationResult.detail ? <p>{generationResult.detail}</p> : null}
            </div>
            <img
              className="result-image"
              src={generationResult.result_image_data_url}
              alt="Сгенерированный результат"
            />
          </section>
        ) : null}
      </section>
    </main>
  );
}
