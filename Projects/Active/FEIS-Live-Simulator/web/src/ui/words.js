// The words and numbers around the drawing and in the three tiles. Pure: a result in, text out.
import { num, plain, apart } from '../engine/text.js';

const NONE = '\u2013';
const JUDGED = { within: 'within your limit', over: 'over your limit', missing: 'no limit typed' };
const span = minutes => (minutes < 120 ? `${num(minutes, 1)} min` : `${num(minutes / 60, 1)} h`);
const pipeName = (size, n) => (size ? `DN${size}` : `${plain(n.bore)} mm`);

export function words(state, r) {
  const { system, size } = state, { status, inputs: n, values: v } = r;
  if (!v) {
    const tile = label => ({ id: label, value: NONE, unit: '', label });
    return {
      callouts: [{ tank: 'Roof tank', tap: 'Top tap', loop: 'Cooling coil' }[system], 'Water speed', 'Pump'].map(title => ({ title, text: NONE })),
      tiles: { tank: ['water flow', 'power used', 'cost per m³'], tap: ['pressure at the top tap', 'power used', 'cost per m³'], loop: ['water flow', 'cooling carried', 'power used'] }[system].map(tile),
      rise: null, scene: 'Cut-open building. Some numbers are missing, so no result is shown.',
    };
  }
  const ok = status === 'ok', moving = v.waterSpeed > 0, check = id => r.checks.find(c => c.id === id)?.result, dry = ok && !moving;

  const speed = check('speed'), shown = n.maxSpeed === null ? num(v.waterSpeed) : apart(v.waterSpeed, n.maxSpeed)[0];
  const water = moving ? { title: `${shown} m/s`, text: JUDGED[speed], result: speed, step: 'speed' } : { title: '0 m/s', text: 'water stands still' };
  const pump = status === 'off' ? { title: 'Pump', text: 'is off' }
    : v.beyond ? { title: 'Pump', text: 'at its end', result: 'over' }
    : { title: 'Pump', text: status === 'shut' ? `${num(v.head, 1)} m, valve shut` : `${num(v.head, 1)} m of head`, step: 'head' };

  let first;
  if (system === 'tank') first = !moving ? { title: 'Roof tank', text: 'no water arrives', ...(status === 'short' && { result: 'over' }) }
    : v.fillMinutes === null ? { title: 'Roof tank', text: 'size not typed' }
    : { title: 'Roof tank', text: `${plain(n.tankVolume)} L in ${span(v.fillMinutes)}`, step: 'fill' };
  else if (system === 'tap') first = !ok ? { title: 'Top tap', text: 'no water arrives', ...(status === 'short' && { result: 'over' }) }
    : { title: `${n.tapNeeded === null ? num(v.tapPressure, 1) : apart(v.tapPressure, n.tapNeeded, 1)[0]} kPa`, text: n.tapNeeded === null ? 'at the top tap' : `tap needs ${plain(n.tapNeeded)}`, result: check('pressure'), step: 'pressure' };
  else first = !moving ? { title: 'Cooling coil', text: 'no water arrives' }
    : v.coolingCarried === null ? { title: 'Cooling coil', text: 'warm-up not typed' }
    : { title: `${num(v.coolingCarried, 1)} kW`, text: n.cooling === null ? 'cooling carried' : `needs ${plain(n.cooling)} kW`, result: check('cooling'), step: 'carried' };

  const flow = { id: 'flow', value: moving ? num(v.flow) : '0', unit: 'L/s', label: 'water flow', step: 'flow' };
  const power = status === 'off' ? { id: 'power', value: '0', unit: 'kW', label: 'power used' }
    : v.power === null ? { id: 'power', value: NONE, unit: '', label: ok && !dry ? 'power, not calculated' : 'power used' }
    : { id: 'power', value: num(v.power), unit: 'kW', label: 'power used', step: 'power' };
  const cost = { id: 'cost', value: v.costPerM3 == null ? NONE : `₱${num(v.costPerM3)}`, unit: '', label: n.price === null || (ok && !dry && v.power === null) ? 'per m³, not calculated' : `per m³, at ₱${plain(n.price)}/kWh`, ...(v.costPerM3 != null && { step: 'cost' }) };
  const tiles = {
    tank: () => [flow, power, cost],
    tap: () => [{ id: 'pressure', value: ok ? num(v.tapPressure, 1) : NONE, unit: ok ? 'kPa' : '', label: 'at the top tap', ...(ok && { step: 'pressure' }) }, power, cost],
    loop: () => [flow, { id: 'carried', value: v.coolingCarried == null ? NONE : num(v.coolingCarried, 1), unit: v.coolingCarried == null ? '' : 'kW', label: 'cooling carried', ...(v.coolingCarried != null && { step: 'carried' }) }, power],
  }[system]();

  const field = { tank: 'lift', tap: 'tapHeight', loop: 'height' }[system], rise = { value: `${plain(n[field])} m`, label: field === 'lift' ? 'lift' : 'height', field };
  const job = { tank: `A pump lifts water ${rise.value} to a tank on the roof`, tap: `A pump sends water ${rise.value} up to the highest tap`, loop: 'A pump sends chilled water round between a chiller on the ground and a coil on the top floor' }[system];
  return {
    callouts: [first, water, pump], tiles, rise,
    scene: `Cut-open building. ${job}, through a ${pipeName(size, n)} pipe. ${moving ? `The water moves at ${shown} m/s, ${JUDGED[speed]}.` : 'The water stands still.'}`,
  };
}
