type KpiCardProps = {
  label: string;
  value: string;
};

export function KpiCard({ label, value }: KpiCardProps) {
  return (
    <article className="card">
      <p className="card-title">{label}</p>
      <div className="card-value">{value}</div>
    </article>
  );
}

