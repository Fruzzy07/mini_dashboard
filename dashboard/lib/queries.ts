import { getServerSupabaseClient } from "@/lib/supabase";

export type DashboardStats = {
  totalOrders: number;
  totalRevenue: number;
  chartData: Array<{
    day: string;
    orders_count: number;
    revenue: number;
  }>;
};

export async function getDashboardStats(): Promise<DashboardStats> {
  const supabase = getServerSupabaseClient();

  const [ordersCountRes, revenueRes, chartRes] = await Promise.all([
    supabase.from("orders").select("order_id", { count: "exact", head: true }),
    supabase.from("orders").select("total_price"),
    supabase.from("daily_order_stats").select("day,orders_count,revenue").order("day", { ascending: true })
  ]);

  if (ordersCountRes.error) throw ordersCountRes.error;
  if (revenueRes.error) throw revenueRes.error;
  if (chartRes.error) throw chartRes.error;

  const totalOrders = ordersCountRes.count ?? 0;
  const totalRevenue =
    (revenueRes.data ?? []).reduce(
      (acc, row) => acc + Number(row.total_price ?? 0),
      0
    ) ?? 0;

  const chartData = (chartRes.data ?? []).map((row) => ({
    day: row.day,
    orders_count: Number(row.orders_count),
    revenue: Number(row.revenue)
  }));

  return { totalOrders, totalRevenue, chartData };
}

