import { useEffect, useState } from "react";
import { TrendingUp, TrendingDown, Minus } from "lucide-react";

export default function MarketPriceChart({ prices = [] }) {
  const [selectedCrop, setSelectedCrop] = useState("ALL");

  useEffect(() => {
    if (selectedCrop !== "ALL" && !prices.some((p) => p.crop_name === selectedCrop)) {
      setSelectedCrop("ALL");
    }
  }, [prices, selectedCrop]);

  if (!prices.length) {
    return (
      <div className="flex-1 flex items-center justify-center text-xs text-slate-500 dark:text-slate-400">
        No matching APMC market records found.
      </div>
    );
  }

  const focusedItem =
    selectedCrop === "ALL" ? null : prices.find((p) => p.crop_name === selectedCrop) || null;

  // Build vertical bars: either 3 bars (Min, Modal, Max) for a particular crop, or Modal bars across crops
  const bars = focusedItem
    ? [
        {
          key: "min",
          label: "Min Price",
          value: Number(focusedItem.min_price_inr || 0),
          fillClass: "fill-emerald-300 dark:fill-emerald-700",
          sub: focusedItem.market_name,
        },
        {
          key: "modal",
          label: "Modal Price",
          value: Number(focusedItem.modal_price_inr || 0),
          fillClass:
            focusedItem.trend === "down"
              ? "fill-rose-500 dark:fill-rose-400"
              : focusedItem.trend === "stable"
                ? "fill-teal-600 dark:fill-teal-400"
                : "fill-emerald-600 dark:fill-emerald-500",
          sub: focusedItem.variety,
        },
        {
          key: "max",
          label: "Max Price",
          value: Number(focusedItem.max_price_inr || 0),
          fillClass: "fill-emerald-800 dark:fill-emerald-300",
          sub: focusedItem.state,
        },
      ]
    : prices.map((p) => ({
        key: p.id || p.crop_name,
        label: p.crop_name.replace(" (Paddy)", ""),
        fullCrop: p.crop_name,
        value: Number(p.modal_price_inr || 0),
        fillClass:
          p.trend === "down"
            ? "fill-rose-500 dark:fill-rose-400"
            : p.trend === "stable"
              ? "fill-teal-600 dark:fill-teal-400"
              : "fill-emerald-600 dark:fill-emerald-500",
        item: p,
      }));

  const rawMax = Math.max(...bars.map((b) => b.value), 100);
  const step = rawMax > 10000 ? 5000 : rawMax > 4000 ? 2000 : 1000;
  const yMax = Math.ceil(rawMax / step) * step;
  const yTicks = [0, 0.25, 0.5, 0.75, 1].map((f) => Math.round(yMax * f));

  // SVG coordinate system
  const svgW = 540;
  const svgH = 265;
  const padL = 54;
  const padR = 16;
  const padT = 24;
  const padB = 46;
  const plotW = svgW - padL - padR;
  const plotH = svgH - padT - padB;
  const slotW = plotW / bars.length;
  const barW = Math.min(focusedItem ? 64 : 36, slotW * 0.58);

  return (
    <div className="flex-1 flex flex-col min-h-0 gap-2.5">
      {/* Crop Selector Pills */}
      <div className="flex items-center gap-1.5 overflow-x-auto pb-1">
        <button
          type="button"
          onClick={() => setSelectedCrop("ALL")}
          className={`shrink-0 px-2.5 py-1 rounded-full text-[11px] font-semibold border transition ${
            selectedCrop === "ALL"
              ? "bg-emerald-700 text-white border-emerald-700"
              : "bg-white dark:bg-slate-800 text-slate-600 dark:text-slate-300 border-emerald-200 dark:border-slate-700 hover:bg-emerald-50 dark:hover:bg-slate-700"
          }`}
        >
          All Crops
        </button>
        {prices.map((p) => (
          <button
            key={p.id || p.crop_name}
            type="button"
            onClick={() => setSelectedCrop(p.crop_name)}
            className={`shrink-0 px-2.5 py-1 rounded-full text-[11px] font-semibold border transition ${
              selectedCrop === p.crop_name
                ? "bg-emerald-700 text-white border-emerald-700"
                : "bg-white dark:bg-slate-800 text-slate-600 dark:text-slate-300 border-emerald-200 dark:border-slate-700 hover:bg-emerald-50 dark:hover:bg-slate-700"
            }`}
          >
            {p.crop_name}
          </button>
        ))}
      </div>

      {/* Vertical SVG Bar Graph */}
      <div className="flex-1 min-h-0 flex items-center justify-center">
        <svg viewBox={`0 0 ${svgW} ${svgH}`} className="w-full h-full max-h-[285px]" role="img" aria-label="APMC Market Price Bar Graph">
          {/* Y-axis gridlines & labels */}
          {yTicks.map((tick) => {
            const y = padT + plotH - (tick / yMax) * plotH;
            return (
              <g key={tick}>
                <line
                  x1={padL}
                  y1={y}
                  x2={svgW - padR}
                  y2={y}
                  className="stroke-slate-200 dark:stroke-slate-700"
                  strokeDasharray={tick === 0 ? undefined : "3 3"}
                  strokeWidth="1"
                />
                <text
                  x={padL - 8}
                  y={y + 3.5}
                  textAnchor="end"
                  className="fill-slate-500 dark:fill-slate-400 text-[10px] font-medium"
                >
                  ₹{tick >= 1000 ? `${(tick / 1000).toFixed(tick % 1000 === 0 ? 0 : 1)}k` : tick}
                </text>
              </g>
            );
          })}

          {/* Vertical Bars */}
          {bars.map((bar, idx) => {
            const barH = Math.max(3, (bar.value / yMax) * plotH);
            const x = padL + idx * slotW + (slotW - barW) / 2;
            const y = padT + plotH - barH;
            const cx = x + barW / 2;

            return (
              <g
                key={bar.key}
                className={bar.fullCrop ? "cursor-pointer group" : ""}
                onClick={() => bar.fullCrop && setSelectedCrop(bar.fullCrop)}
              >
                <rect
                  x={x}
                  y={y}
                  width={barW}
                  height={barH}
                  rx="6"
                  className={`${bar.fillClass} transition-opacity group-hover:opacity-85`}
                />
                <text
                  x={cx}
                  y={Math.max(12, y - 5)}
                  textAnchor="middle"
                  className="fill-slate-700 dark:fill-slate-200 text-[9.5px] font-bold"
                >
                  ₹{bar.value.toLocaleString("en-IN")}
                </text>
                <text
                  x={cx}
                  y={padT + plotH + 15}
                  textAnchor="middle"
                  className="fill-slate-600 dark:fill-slate-300 text-[10px] font-semibold"
                >
                  {bar.label.length > 10 ? `${bar.label.slice(0, 9)}…` : bar.label}
                </text>
                {bar.sub && (
                  <text
                    x={cx}
                    y={padT + plotH + 28}
                    textAnchor="middle"
                    className="fill-slate-400 dark:fill-slate-500 text-[9px]"
                  >
                    {bar.sub}
                  </text>
                )}
              </g>
            );
          })}
        </svg>
      </div>

      {/* Footer Info / Particular Crop Summary */}
      {focusedItem ? (
        <div className="p-2.5 rounded-xl bg-emerald-50/70 dark:bg-slate-800/80 border border-emerald-100 dark:border-slate-700 text-xs flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <span className="font-bold text-slate-900 dark:text-white">{focusedItem.crop_name}</span>
            <span className="text-slate-500 dark:text-slate-400">
              ({focusedItem.variety} • {focusedItem.market_name}, {focusedItem.state})
            </span>
          </div>
          <div className="flex items-center gap-1.5 font-semibold">
            {focusedItem.trend === "up" && (
              <span className="inline-flex items-center gap-1 text-emerald-700 dark:text-emerald-400">
                <TrendingUp className="w-3.5 h-3.5" /> Rising
              </span>
            )}
            {focusedItem.trend === "down" && (
              <span className="inline-flex items-center gap-1 text-rose-600 dark:text-rose-400">
                <TrendingDown className="w-3.5 h-3.5" /> Falling
              </span>
            )}
            {focusedItem.trend === "stable" && (
              <span className="inline-flex items-center gap-1 text-slate-500 dark:text-slate-400">
                <Minus className="w-3.5 h-3.5" /> Stable
              </span>
            )}
          </div>
        </div>
      ) : (
        <div className="text-[11px] text-slate-500 dark:text-slate-400 flex flex-wrap items-center justify-between gap-2 px-1">
          <span>Tip: Click any crop pill or bar above to view its Min / Modal / Max bar graph.</span>
          <span className="flex items-center gap-2.5">
            <span className="inline-flex items-center gap-1">
              <span className="w-2 h-2 rounded-sm bg-emerald-600 inline-block" /> Up
            </span>
            <span className="inline-flex items-center gap-1">
              <span className="w-2 h-2 rounded-sm bg-teal-600 inline-block" /> Stable
            </span>
            <span className="inline-flex items-center gap-1">
              <span className="w-2 h-2 rounded-sm bg-rose-500 inline-block" /> Down
            </span>
          </span>
        </div>
      )}
    </div>
  );
}
