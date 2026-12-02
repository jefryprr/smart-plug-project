import type { DeviceSummary } from "@smartplug/api-contract";
import { formatNumber } from "@/lib/format";
import { StatusBadge } from "./StatusBadge";

export function TemperatureReading({ device }: { device: DeviceSummary }) {
  const value = device.state.temperature_c;
  const valid = device.state.temperature_valid;
  return (
    <section className="panel" aria-labelledby="temperature-title">
      <div className="panel-head">
        <div>
          <h2 id="temperature-title">Suhu perangkat</h2>
          <p className="muted">DS18B20 internal enclosure · monitoring, bukan proteksi safety-rated</p>
        </div>
        <StatusBadge
          label={valid ? "Valid" : "Tidak valid"}
          tone={valid ? "ok" : "warn"}
        />
      </div>
      <dl className="reading-grid">
        <div>
          <dt>Suhu</dt>
          <dd>{valid && value !== null && value !== undefined ? `${formatNumber(value, 1)} °C` : "-"}</dd>
          <span className="muted small">
            {valid ? "Pembacaan DS18B20 pada GPIO11" : "Sensor belum mengirim pembacaan valid"}
          </span>
        </div>
        <div>
          <dt>Ambang peringatan</dt>
          <dd>70 °C</dd>
          <span className="muted small">Peringatan firmware; TCO 96 °C tetap proteksi hardware</span>
        </div>
      </dl>
    </section>
  );
}
