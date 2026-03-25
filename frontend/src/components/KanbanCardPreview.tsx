import type { Card } from "@/lib/kanban";
import { CardBody } from "@/components/CardBody";

type KanbanCardPreviewProps = {
  card: Card;
};

export const KanbanCardPreview = ({ card }: KanbanCardPreviewProps) => (
  <article className="rounded-2xl border border-transparent bg-white px-4 py-4 shadow-[0_18px_32px_rgba(3,33,71,0.16)]">
    <CardBody card={card} />
  </article>
);
