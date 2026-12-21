"use client";

import { useState } from "react";

export function FaqList({
  items,
}: {
  items: { q: string; a: string }[];
}) {
  const [open, setOpen] = useState(0);

  return (
    <div className="mt-10 divide-y divide-border border-y border-border">
      {items.map((item, index) => {
        const expanded = open === index;
        const panelId = `faq-panel-${index}`;
        const buttonId = `faq-button-${index}`;
        return (
          <div key={item.q}>
            <h3>
              <button
                id={buttonId}
                type="button"
                className="flex min-h-16 w-full items-center justify-between gap-6 py-5 text-left text-lg"
                aria-expanded={expanded}
                aria-controls={panelId}
                onClick={() => setOpen(expanded ? -1 : index)}
              >
                <span>{item.q}</span>
                <span
                  aria-hidden="true"
                  className={`faq-icon text-2xl leading-none text-muted-foreground ${expanded ? "is-open" : ""}`}
                >
                  +
                </span>
              </button>
            </h3>
            <div
              id={panelId}
              role="region"
              aria-labelledby={buttonId}
              className={`faq-panel ${expanded ? "is-open" : ""}`}
            >
              <div>
                <p className="max-w-3xl pb-6 text-muted-foreground">{item.a}</p>
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}
