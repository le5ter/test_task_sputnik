"use client";

import { useState } from "react";
import { Alert, Badge, Button, Card, Col, Container, Row } from "react-bootstrap";
import { AlertsTable } from "@/components/AlertsTable";
import { EditFileModal } from "@/components/EditFileModal";
import { FilesTable } from "@/components/FilesTable";
import { UploadModal } from "@/components/UploadModal";
import { useAlerts } from "@/hooks/useAlerts";
import { useFiles } from "@/hooks/useFiles";
import type { FileItem } from "@/types/file";

export default function Page() {
  const [showUpload, setShowUpload] = useState(false);
  const [editingFile, setEditingFile] = useState<FileItem | null>(null);
  const [alertsReloadToken, setAlertsReloadToken] = useState(0);

  const filesState = useFiles();
  const alertsState = useAlerts(alertsReloadToken);

  const errorMessage = filesState.error ?? alertsState.error;

  async function handleUpload(title: string, file: File) {
    await filesState.handleUpload(title, file);
    setAlertsReloadToken((value) => value + 1);
  }

  async function handleUpdate(fileId: string, title: string) {
    await filesState.handleUpdate(fileId, title);
  }

  async function handleDelete(file: FileItem) {
    if (!confirm(`Удалить файл «${file.title}»?`)) {
      return;
    }

    await filesState.handleDelete(file.id);
    setAlertsReloadToken((value) => value + 1);
  }

  function handleRefresh() {
    void filesState.reload();
    setAlertsReloadToken((value) => value + 1);
  }

  return (
    <Container fluid className="py-4 px-4 bg-light min-vh-100">
      <Row className="justify-content-center">
        <Col xxl={10} xl={11}>
          <Card className="shadow-sm border-0 mb-4">
            <Card.Body className="p-4">
              <div className="d-flex justify-content-between align-items-start gap-3 flex-wrap">
                <div>
                  <h1 className="h3 mb-2">Управление файлами</h1>
                  <p className="text-secondary mb-0">
                    Загрузка файлов, просмотр статусов обработки и ленты алертов.
                  </p>
                </div>
                <div className="d-flex gap-2">
                  <Button variant="outline-secondary" onClick={handleRefresh}>
                    Обновить
                  </Button>
                  <Button variant="primary" onClick={() => setShowUpload(true)}>
                    Добавить файл
                  </Button>
                </div>
              </div>
            </Card.Body>
          </Card>

          {errorMessage ? (
            <Alert variant="danger" className="shadow-sm">
              {errorMessage}
            </Alert>
          ) : null}

          <Card className="shadow-sm border-0 mb-4">
            <Card.Header className="bg-white border-0 pt-4 px-4">
              <div className="d-flex justify-content-between align-items-center">
                <h2 className="h5 mb-0">Файлы</h2>
                <Badge bg="secondary">{filesState.total}</Badge>
              </div>
            </Card.Header>
            <Card.Body className="px-4 pb-4">
              <FilesTable
                files={filesState.files}
                total={filesState.total}
                offset={filesState.offset}
                pageSize={filesState.pageSize}
                isLoading={filesState.isLoading}
                onPageChange={filesState.setOffset}
                onEdit={setEditingFile}
                onDelete={(file) => void handleDelete(file)}
              />
            </Card.Body>
          </Card>

          <Card className="shadow-sm border-0">
            <Card.Header className="bg-white border-0 pt-4 px-4">
              <div className="d-flex justify-content-between align-items-center">
                <h2 className="h5 mb-0">Алерты</h2>
                <Badge bg="secondary">{alertsState.total}</Badge>
              </div>
            </Card.Header>
            <Card.Body className="px-4 pb-4">
              <AlertsTable
                alerts={alertsState.alerts}
                total={alertsState.total}
                offset={alertsState.offset}
                pageSize={alertsState.pageSize}
                isLoading={alertsState.isLoading}
                onPageChange={alertsState.setOffset}
              />
            </Card.Body>
          </Card>
        </Col>
      </Row>

      <UploadModal
        show={showUpload}
        onHide={() => setShowUpload(false)}
        onSubmit={handleUpload}
      />

      <EditFileModal
        file={editingFile}
        show={editingFile !== null}
        onHide={() => setEditingFile(null)}
        onSubmit={handleUpdate}
      />
    </Container>
  );
}
