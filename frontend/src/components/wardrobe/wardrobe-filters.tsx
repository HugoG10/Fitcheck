import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { categories, seasons } from "@/lib/wardrobe-options";

export function WardrobeFilters({
  query,
}: {
  query: {
    q?: string;
    category?: string;
    color?: string;
    style?: string;
    season?: string;
  };
}) {
  return (
    <form className="mt-8 grid gap-3 md:grid-cols-5" method="get">
      <Input
        name="q"
        defaultValue={query.q ?? ""}
        placeholder="Search"
        aria-label="Search wardrobe"
      />
      <select
        name="category"
        defaultValue={query.category ?? ""}
        aria-label="Filter by category"
        className="min-h-11 rounded-md border border-border bg-card px-3 text-sm"
      >
        <option value="">All categories</option>
        {categories.map((item) => (
          <option key={item.id} value={item.id}>
            {item.label}
          </option>
        ))}
      </select>
      <Input
        name="color"
        defaultValue={query.color ?? ""}
        placeholder="Color"
        aria-label="Filter by color"
      />
      <Input
        name="style"
        defaultValue={query.style ?? ""}
        placeholder="Style"
        aria-label="Filter by style"
      />
      <select
        name="season"
        defaultValue={query.season ?? ""}
        aria-label="Filter by season"
        className="min-h-11 rounded-md border border-border bg-card px-3 text-sm"
      >
        <option value="">All seasons</option>
        {seasons.map((item) => (
          <option key={item.id} value={item.id}>
            {item.label}
          </option>
        ))}
      </select>
      <Button type="submit" className="md:col-span-5 md:w-fit">
        Apply filters
      </Button>
    </form>
  );
}
