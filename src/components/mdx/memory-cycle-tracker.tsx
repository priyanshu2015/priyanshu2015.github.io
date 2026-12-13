"use client";

import { useState } from "react";

type Product = "HBM" | "Conventional DRAM" | "NAND";
const scenarios = {
  "HBM": { intensity: -15, supply: 25 },
  "Conventional DRAM": { intensity: -10, supply: 25 },
  "NAND": { intensity: 5, supply: 65 },
} satisfies Record<Product, { intensity: number; supply: number }>;

const signed = (value: number) => `${value > 0 ? "+" : ""}${Number(value.toFixed(1))}%`;

function Slider({ name, value, min, max, onChange }: { name: string; value: number; min: number; max: number; onChange: (value: number) => void }) {
  return (
    <label className="block space-y-2">
      <span className="flex items-start justify-between gap-4 text-sm">
        <span>{name}</span>
        <span className="font-mono font-semibold tabular-nums">{signed(value)}</span>
      </span>
      <input aria-label={name} type="range" min={min} max={max} step={1} value={value}
        onChange={(event) => onChange(Number(event.target.value))}
        className="block w-full accent-current" />
    </label>
  );
}

function Comparison({ title, firstLabel, secondLabel, first, second, max }: { title: string; firstLabel: string; secondLabel: string; first: number; second: number; max: number }) {
  return (
    <div className="space-y-2">
      <div className="text-sm font-semibold">{title}</div>
      {[
        { label: firstLabel, value: first, color: "bg-sky-600 dark:bg-sky-500" },
        { label: secondLabel, value: second, color: "bg-amber-600 dark:bg-amber-500" },
      ].map(({ label, value, color }) => (
        <div key={label}>
          <div className="mb-1 flex justify-between gap-2 text-xs">
            <span>{label}</span><span className="font-mono tabular-nums">{Number(value.toFixed(1))}</span>
          </div>
          <div className="relative h-4 rounded bg-muted" role="img" aria-label={`${label}: index ${value.toFixed(1)}`}>
            <div className={`h-full rounded ${color}`} style={{ width: `${value / max * 100}%` }} />
            <div className="absolute inset-y-0 border-l border-foreground/60" style={{ left: `${100 / max * 100}%` }} />
          </div>
        </div>
      ))}
      <div className="text-xs text-muted-foreground">Horizontal axis: index (0–{max}); starting level = 100 (vertical marker)</div>
    </div>
  );
}

export function MemoryCycleTracker() {
  const [product, setProduct] = useState<Product>("HBM");
  const [demand, setDemand] = useState(50);
  const [compute, setCompute] = useState(50);
  const [intensity, setIntensity] = useState(scenarios.HBM.intensity);
  const [supply, setSupply] = useState(scenarios.HBM.supply);
  const [activePreset, setActivePreset] = useState<string | null>("Selective offloading");
  const presetFor = (name: string, next: Product) => {
    switch (name) {
      case "Selective offloading": return { demand: 50, compute: 50, intensity: next === "NAND" ? 5 : next === "HBM" ? -15 : -10, supply: next === "NAND" ? 65 : 25 };
      case "AI demand surge": return { demand: 100, compute: 100, intensity: next === "NAND" ? 20 : -20, supply: 25 };
      case "Shift to SSDs": return { demand: 20, compute: 20, intensity: next === "NAND" ? 30 : -35, supply: 25 };
      case "Broad oversupply": return { demand: 5, compute: 20, intensity: next === "NAND" ? 5 : -20, supply: 30 };
      default: return { demand, compute, ...scenarios[next] };
    }
  };
  const applyPreset = (name: string, next: Product) => {
    const values = presetFor(name, next);
    setDemand(values.demand); setCompute(values.compute); setIntensity(values.intensity); setSupply(values.supply);
    setActivePreset(name);
  };
  const choose = (next: Product) => {
    setProduct(next);
    if (activePreset) applyPreset(activePreset, next);
    else { setIntensity(scenarios[next].intensity); setSupply(scenarios[next].supply); }
  };
  const aiDemand = 100 + demand;
  const aiCompute = 100 + compute;
  const served = Math.min(aiDemand, aiCompute);
  const memoryNeeded = served * (1 + intensity / 100);
  const available = 100 + supply;
  const gap = (available / memoryNeeded - 1) * 100;
  const breakEven = available / (1 + intensity / 100) - 100;
  const scaleMax = Math.ceil(Math.max(100, aiDemand, aiCompute, memoryNeeded, available) / 50) * 50 + 50;
  const label = gap > 0.05 ? "Surplus" : gap < -0.05 ? "Shortage" : "Balanced";

  const presets = ["Selective offloading", "AI demand surge", "Shift to SSDs", "Broad oversupply"];
  return (
    <section className="not-prose my-8 rounded-xl border p-4 sm:p-6" aria-label="Interactive memory demand and supply calculator">
      <div className="mb-2 text-lg font-semibold">AI memory cycle calculator</div>
      <p className="mb-4 text-sm text-muted-foreground">Illustrative inputs, not industry forecasts. Change the assumptions for each product and see how the balance moves.</p>
      <div className="mb-5 flex flex-wrap gap-2" role="group" aria-label="Memory type">
        {(Object.keys(scenarios) as Product[]).map((name) => (
          <button key={name} type="button" aria-pressed={name === product} onClick={() => choose(name)}
            className={`rounded-md border px-3 py-1.5 text-xs font-medium focus-visible:outline focus-visible:outline-2 ${name === product ? "bg-foreground text-background" : "bg-background text-foreground"}`}>
            {name}
          </button>
        ))}
      </div>
      <div className="mb-5">
        <div className="mb-2 text-xs font-medium text-muted-foreground">Illustrative cases (not forecasts)</div>
        <div className="flex flex-wrap gap-2">
          {presets.map((name) => (
            <button key={name} type="button" aria-pressed={name === activePreset} className={`rounded-md border px-3 py-1.5 text-xs focus-visible:outline focus-visible:outline-2 ${name === activePreset ? "bg-foreground text-background" : "hover:bg-muted"}`}
              onClick={() => applyPreset(name, product)}>
              {name}
            </button>
          ))}
        </div>
      </div>
      <div className="mb-6 grid grid-cols-2 gap-3 sm:grid-cols-4" aria-live="polite">
        {[
          { label: "AI workload served", value: served - 100 },
          { label: `${product} per workload`, value: intensity },
          { label: "Resulting memory demand", value: memoryNeeded - 100 },
          { label: "Physical memory supply", value: supply },
        ].map(({ label, value }) => (
          <div key={label} className="rounded-md border p-3">
            <div className="text-xs text-muted-foreground">{label}</div>
            <div className="mt-1 text-lg font-semibold tabular-nums">{signed(value)}</div>
          </div>
        ))}
      </div>
      <div className="grid gap-6 sm:grid-cols-2">
        <div className="space-y-4">
          <div className="text-xs font-semibold uppercase tracking-wide text-muted-foreground">1. AI demand and compute supply</div>
          <Slider name="Requested concurrent AI workload growth" value={demand} min={-50} max={200} onChange={(value) => { setActivePreset(null); setDemand(value); }} />
          <Slider name="Effective compute capacity growth" value={compute} min={-50} max={200} onChange={(value) => { setActivePreset(null); setCompute(value); }} />
          <Comparison title="Workload vs. compute available" firstLabel="AI workloads requested" secondLabel="Effective compute capacity" first={aiDemand} second={aiCompute} max={scaleMax} />
          <div className="rounded-md bg-muted p-3 text-sm">Workload actually served: <strong>{served.toFixed(0)}</strong> (starting level 100)</div>
        </div>
        <div className="space-y-4">
          <div className="text-xs font-semibold uppercase tracking-wide text-muted-foreground">2. Memory efficiency / intensity</div>
          <Slider name={`${product} required per equivalent workload`} value={intensity} min={-90} max={100} onChange={(value) => { setActivePreset(null); setIntensity(value); }} />
          <p className="text-xs text-muted-foreground">Negative = less memory needed per workload. Positive = more memory needed, e.g. greater SSD offloading or longer context.</p>
          <div className="text-xs font-semibold uppercase tracking-wide text-muted-foreground">3. Memory demand and supply</div>
          <Slider name={`${product} physical supply growth`} value={supply} min={-50} max={100} onChange={(value) => { setActivePreset(null); setSupply(value); }} />
          <Comparison title={`${product} requirement vs. supply`} firstLabel="Memory needed after efficiency" secondLabel="Physical memory supply" first={memoryNeeded} second={available} max={scaleMax} />
          <div className="rounded-md bg-muted p-3 text-sm" aria-live="polite">
            <span className="font-semibold">{label}: {Math.abs(gap).toFixed(1)}% of demand</span>
            <div className="mt-1 text-xs text-muted-foreground">Served workload growth needed to absorb supply: {signed(breakEven)}.</div>
          </div>
        </div>
      </div>
      <p className="mt-4 text-xs leading-relaxed text-muted-foreground">Both markets start balanced at index 100. Served workload is the smaller of requested load and effective compute capacity. Required memory = served workload × memory per workload. This models one comparable inference cohort, not global chip shipments, prices or total DRAM/NAND demand. Compute capacity includes performance improvements; it is not capex. The preset values are hypothetical, independent of Mirae forecasts.</p>
      <button type="button" className="mt-3 rounded-md border px-3 py-1.5 text-xs" onClick={() => { setProduct("HBM"); applyPreset("Selective offloading", "HBM"); }}>Reset assumptions</button>
    </section>
  );
}
