/** Place a floating box (fixed position) under `anchor`, kept inside the viewport. */
export function placeBelow(anchor: Element, width: number, gap = 6): { left: number; top: number; above: boolean } {
  const r = anchor.getBoundingClientRect();
  const margin = 8;
  const w = Math.min(width, window.innerWidth - margin * 2);
  let left = r.left + r.width / 2 - w / 2;
  left = Math.max(margin, Math.min(left, window.innerWidth - w - margin));
  const above = r.bottom + 180 > window.innerHeight && r.top > 200;
  return { left, top: above ? r.top - gap : r.bottom + gap, above };
}
