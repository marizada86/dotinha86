// Símbolo oficial da Marizete (arte do Marizverso; ver public/marizete/MANIFEST.md).
export function MarizeteIcon({ size = 18 }) {
  return (
    <img src="/marizete/marizete-1x.png"
         srcSet="/marizete/marizete-1x.png 1x, /marizete/marizete-2x.png 2x, /marizete/marizete-4x.png 4x"
         width={size} height={size} alt="Marizetes" style={{ verticalAlign: "-3px" }} />
  );
}
