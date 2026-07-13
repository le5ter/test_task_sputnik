import { Button } from "react-bootstrap";

type PaginationControlsProps = {
  total: number;
  limit: number;
  offset: number;
  onChange: (offset: number) => void;
};

export function PaginationControls({
  total,
  limit,
  offset,
  onChange,
}: PaginationControlsProps) {
  const page = Math.floor(offset / limit) + 1;
  const totalPages = Math.max(1, Math.ceil(total / limit));

  return (
    <div className="d-flex justify-content-between align-items-center mt-3">
      <span className="text-secondary small">
        Страница {page} из {totalPages} (всего: {total})
      </span>
      <div className="d-flex gap-2">
        <Button
          size="sm"
          variant="outline-secondary"
          disabled={offset === 0}
          onClick={() => onChange(Math.max(0, offset - limit))}
        >
          Назад
        </Button>
        <Button
          size="sm"
          variant="outline-secondary"
          disabled={offset + limit >= total}
          onClick={() => onChange(offset + limit)}
        >
          Вперёд
        </Button>
      </div>
    </div>
  );
}
