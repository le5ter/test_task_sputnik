"use client";

import { FormEvent, useEffect, useState } from "react";
import { Button, Form, Modal } from "react-bootstrap";
import type { FileItem } from "@/types/file";

type EditFileModalProps = {
  file: FileItem | null;
  show: boolean;
  onHide: () => void;
  onSubmit: (fileId: string, title: string) => Promise<void>;
};

export function EditFileModal({
  file,
  show,
  onHide,
  onSubmit,
}: EditFileModalProps) {
  const [title, setTitle] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  useEffect(() => {
    setTitle(file?.title ?? "");
    setErrorMessage(null);
  }, [file]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!file || !title.trim()) {
      setErrorMessage("Укажите название");
      return;
    }

    setIsSubmitting(true);
    setErrorMessage(null);

    try {
      await onSubmit(file.id, title.trim());
      onHide();
    } catch (error) {
      setErrorMessage(error instanceof Error ? error.message : "Произошла ошибка");
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <Modal show={show} onHide={onHide} centered>
      <Form onSubmit={handleSubmit}>
        <Modal.Header closeButton>
          <Modal.Title>Изменить название</Modal.Title>
        </Modal.Header>
        <Modal.Body>
          {errorMessage ? (
            <div className="alert alert-danger py-2">{errorMessage}</div>
          ) : null}
          <Form.Control
            value={title}
            onChange={(event) => setTitle(event.target.value)}
            placeholder="Название файла"
          />
        </Modal.Body>
        <Modal.Footer>
          <Button variant="outline-secondary" onClick={onHide}>
            Отмена
          </Button>
          <Button type="submit" variant="primary" disabled={isSubmitting}>
            {isSubmitting ? "Сохранение..." : "Сохранить"}
          </Button>
        </Modal.Footer>
      </Form>
    </Modal>
  );
}
