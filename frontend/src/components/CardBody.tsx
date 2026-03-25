import type { Card } from "@/lib/kanban";

type CardBodyProps = {
  card: Card;
  children?: React.ReactNode;
};

export const CardBody = ({ card, children }: CardBodyProps) => (
  <div className="flex items-start justify-between gap-3">
    <div>
      <h4 className="font-display text-base font-semibold text-[var(--navy-dark)]">
        {card.title}
      </h4>
      <p className="mt-2 text-sm leading-6 text-[var(--gray-text)]">
        {card.details}
      </p>
    </div>
    {children}
  </div>
);
