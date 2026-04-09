import { KpiCard } from "@/components/kpi-card";
import { OrdersChart } from "@/components/orders-chart";
import { getDashboardStats } from "@/lib/queries";

function formatKzt(value: number): string {
  return new Intl.NumberFormat("ru-KZ", {
    style: "currency",
    currency: "KZT",
    maximumFractionDigits: 0
  }).format(value);
}

export default async function HomePage() {
  const stats = await getDashboardStats();

  return (
    <main className="container">
      <section className="header">
        <h1>{process.env.NEXT_PUBLIC_APP_TITLE ?? "GBC Analytics Dashboard"}</h1>
        <p>RetailCRM orders synced to Supabase with real-time KPI visibility.</p>
      </section>

      <section className="kpi-grid">
        <KpiCard label="Total Orders" value={stats.totalOrders.toLocaleString()} />
        <KpiCard label="Total Revenue" value={formatKzt(stats.totalRevenue)} />
      </section>

      <OrdersChart data={stats.chartData} />
    </main>
  );
}

