// Two branches of paired leaves, open at the top. Drawn around the origin
// in a 24-unit box; colour comes from the parent so the map and its legend
// can each hold contrast against their own background.
const LEAF = "M0 0C1.6 -1.7 4 -1.9 5.6 -0.4C4 1.2 1.6 1.5 0 0Z";
const RADIUS = 7.6;
const LEAF_ANGLES = [78, 50, 22, -6, -34, -58];

export function LaurelWreath() {
  return (
    <>
      {[1, -1].map((side) => (
        <g key={side} transform={`scale(${side} 1)`}>
          <path d="M0.4 8.4A8.4 8.4 0 0 0 5.4 -6.4" fill="none" />
          {LEAF_ANGLES.map((angle) => {
            const radians = (angle * Math.PI) / 180;
            const x = (Math.cos(radians) * RADIUS).toFixed(2);
            const y = (Math.sin(radians) * RADIUS).toFixed(2);
            return <g key={angle} transform={`translate(${x} ${y})`}>
              <path d={LEAF} transform={`rotate(${angle - 62})`} />
              <path d={LEAF} transform={`rotate(${angle - 122}) scale(0.8)`} />
            </g>;
          })}
        </g>
      ))}
    </>
  );
}
