// Numbers as people read them. No locale is used, so every phone and every report shows the same text.

const group = whole => whole.replace(/\B(?=(\d{3})+(?!\d))/g, ',');

export function num(value, places = 2) {
  const [whole, part] = Math.abs(value).toFixed(places).split('.');
  const text = group(whole) + (part ? `.${part}` : '');
  return value < 0 && Number(value.toFixed(places)) !== 0 ? `\u2212${text}` : text;
}

// A typed or sample number without needless zeros: 13, 2.5, 1,000.
export function plain(value) {
  const [whole, part] = String(Number(Math.abs(value).toFixed(6))).split('.');
  return (value < 0 ? '\u2212' : '') + group(whole) + (part ? `.${part}` : '');
}

// Two numbers that differ must not look equal on screen: "1.50 is over 1.50" helps nobody.
export function apart(a, b, places = 2) {
  let p = places;
  while (a !== b && p < 6 && num(a, p) === num(b, p)) p++;
  return [num(a, p), num(b, p)];
}
