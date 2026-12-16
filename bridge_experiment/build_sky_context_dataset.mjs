import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.dirname(fileURLToPath(import.meta.url));
const source = JSON.parse(fs.readFileSync(path.join(root, "context_scenarios.json"), "utf8"));

const cases = source.cases.map((row, index) => {
  const winterOffsets = [-8, -5, -2, 0, 3, 6, 9];
  const otherLongitudes = [35, 75, 110, 150, 195, 225, 315];
  const solarLongitude = row.winter
    ? 270 + winterOffsets[index % winterOffsets.length]
    : otherLongitudes[index % otherLongitudes.length];
  const daylight = row.winter ? 8.7 + (index % 4) * 0.15 : 11.5 + (index % 5) * 0.7;
  const noonAltitude = row.winter ? 20 + (index % 5) : 34 + (index % 6) * 5;
  return {
    ...row,
    season_label_for_evaluation_only: row.winter ? "winter" : "other",
    sky_observation: {
      solar_ecliptic_longitude_deg: solarLongitude,
      daylight_hours: Number(daylight.toFixed(2)),
      solar_noon_altitude_deg: noonAltitude,
      pleiades_visible_during_night: row.winter || index % 3 === 0,
      hemisphere: "north",
      provenance: "controlled experimental stimulus; not a historical observation record"
    }
  };
});

const output = {
  scenario_set_id: "T5-T3-T4-SKY-CONTEXT-v2",
  derived_from: source.scenario_set_id,
  construction_status: "controlled_synthetic_astronomical_stimulus_for_mechanics_test",
  warning: "Solar and daylight values are controlled stimuli around or away from the northern winter-solstice state; they are not location-specific ephemeris calculations.",
  cases
};
fs.writeFileSync(path.join(root, "context_scenarios_sky.json"), JSON.stringify(output, null, 2) + "\n");
console.log(JSON.stringify({ scenario_set_id: output.scenario_set_id, cases: cases.length }, null, 2));

