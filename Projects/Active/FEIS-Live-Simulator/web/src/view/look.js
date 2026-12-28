// How the result looks: colour for water speed, and what moves. One blue scale, light is slow and dark is fast.
const STOPS = [[0, [190, 215, 237]], [0.5, [120, 173, 216]], [0.75, [46, 118, 178]], [1, [9, 56, 102]]];

export function speedColour(speed, max) {
  const t = Math.min(1, speed / max), i = Math.max(1, STOPS.findIndex(s => t <= s[0])), [t0, a] = STOPS[i - 1], [t1, b] = STOPS[i];
  return a.map((c, k) => Math.round(c + (b[k] - c) * (t - t0) / (t1 - t0)));
}

export const css = rgb => `rgb(${rgb.join(',')})`;
export const legendGradient = `linear-gradient(90deg, ${STOPS.map(([t, c]) => `${css(c)} ${t * 100}%`).join(', ')})`;

// The scale follows the user's own limit, so the same colour always means "this close to my limit".
export const legendMax = inputs => Number(((inputs.maxSpeed ?? 1.5) * 16 / 15).toFixed(2));

export function lookOf(result, inputs) {
  const v = result.values ?? { flow: 0, waterSpeed: 0 }, max = legendMax(inputs);
  return {
    max, speed: v.waterSpeed, flowing: v.waterSpeed > 0, colour: speedColour(v.waterSpeed, max),
    valve: (inputs.valve ?? 100) / 100, pump: result.values ? inputs.pumpSpeed / 100 : 0,
    // The top tap: 0 is dry, 1 is the pressure it needs or more.
    tap: v.tapPressure === undefined || v.waterSpeed === 0 ? 0 : Math.min(1, Math.max(0.15, v.tapPressure / Math.max(1, inputs.tapNeeded ?? 100))),
  };
}
