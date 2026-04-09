"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";

type ChartPoint = {
  day: string;
  orders_count: number;
  revenue: number;
};

type OrdersChartProps = {
  data: ChartPoint[];
};

type TooltipPayloadItem = {
  payload: ChartPoint;
};

function CustomTooltip({
  active,
  label,
  payload
}: {
  active?: boolean;
  label?: string | number;
  payload?: TooltipPayloadItem[];
}) {
  if (!active || !payload?.length) return null;

  const row = payload[0].payload;
  const revenueText = new Intl.NumberFormat("ru-KZ", {
    maximumFractionDigits: 0
  }).format(row.revenue);

  return (
    <div
      style={{
        background: "#ffffff",
        border: "1px solid #d6dde6",
        borderRadius: 10,
        padding: "10px 12px",
        boxShadow: "0 8px 18px rgba(17, 35, 60, 0.08)"
      }}
    >
      <div style={{ color: "#243447", marginBottom: 4 }}>{label}</div>
      <div style={{ color: "#0f766e" }}>revenue: {revenueText} KZT</div>
      <div style={{ color: "#0f766e", marginTop: 4 }}>orders_count: {row.orders_count}</div>
    </div>
  );
}

export function OrdersChart({ data }: OrdersChartProps) {
  const hasSinglePoint = data.length === 1;
  const formatKzt = (value: number) =>
    new Intl.NumberFormat("ru-KZ", {
      maximumFractionDigits: 0
    }).format(value);

  return (
    <section className="card chart-wrapper">
      <p className="card-title">Revenue Per Day</p>
      <div style={{ width: "100%", height: 260, marginTop: 12 }}>
        <ResponsiveContainer>
          <BarChart data={data} margin={{ top: 8, right: 12, left: 8, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e5ebf2" vertical={false} />
            <XAxis dataKey="day" stroke="#6f8091" />
            <YAxis
              stroke="#6f8091"
              allowDecimals={false}
              width={92}
              tickFormatter={(value) => formatKzt(Number(value))}
            />
            <Tooltip cursor={false} content={<CustomTooltip />} />
            <Bar
              dataKey="revenue"
              fill="#0f766e"
              radius={[8, 8, 0, 0]}
              barSize={hasSinglePoint ? 80 : 28}
              maxBarSize={80}
            >
              {data.map((_, index) => (
                <Cell key={`cell-${index}`} fill="#0f766e" />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </section>
  );
}
